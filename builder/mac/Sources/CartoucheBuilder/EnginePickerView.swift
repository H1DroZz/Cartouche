//
//  EnginePickerView.swift
//  Cartouche Builder
//
//  The build engine setting, in the settings' Builds page: "Automatic" by
//  default, or one engine of the engine's registry. The choices come from
//  `api engines` (BuilderKit's Engine.engines, engines.py's list_engines),
//  never named here, so an engine added to the registry appears in the app
//  without a change to it. The choice is saved as `api config engine <id|auto>`
//  (Engine.setEngine), or in config.json itself while the engine cannot run
//  yet, as the engine saves its settings (SettingsFile).
//
//  The same catalog of engines gives the game sheets' badge its label
//  (EngineCatalog below).
//

import BuilderKit
import SwiftUI

/// The engine picker of the settings, "Automatic" unless the player chose
/// one engine for every game.
struct EnginePickerView: View {
    @EnvironmentObject private var model: AppModel
    @State private var selection = "auto"
    @StateObject private var catalog = EngineCatalog()

    var body: some View {
        Picker(tr("settings.engine", "Build engine"), selection: $selection) {
            Text(tr("settings.engineAutomatic", "Automatic")).tag("auto")
            ForEach(catalog.entries) { entry in
                Text(entry.label).tag(entry.id)
            }
        }
        .onChange(of: selection, initial: false) { _, value in
            save(value)
        }
        .task(id: model.engine != nil) {
            await catalog.load(model.engine)
            selection = await current()
        }
    }

    /// The engine the settings name now: `api config`'s answer when the
    /// engine runs, the settings file itself before (SettingsFile).
    private func current() async -> String {
        if let engine = model.engine,
           let answer = try? await engine.api(EngineConfigAnswer.self, ["config"]) {
            return answer.config.engine ?? "auto"
        }
        return Self.saved(model.home) ?? "auto"
    }

    /// Saves the choice: `api config engine VALUE` when the engine runs, else
    /// in the settings file as the engine saves them (SettingsFile.write).
    private func save(_ value: String) {
        guard let engine = model.engine else {
            do {
                try SettingsFile.write(["engine": value], model.home)
            } catch {
                model.show(error, origin: "settings")
            }
            return
        }
        Task {
            do {
                _ = try await engine.setEngine(value)
            } catch {
                model.show(error, origin: "settings")
            }
        }
    }

    /// The engine value of the settings file at HOME, read as it is saved.
    private static func saved(_ home: BuilderHome) -> String? {
        guard let data = try? Data(contentsOf: home.config),
              let object = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any] else { return nil }
        return object["engine"] as? String
    }
}

/// `api config`'s answer, as far as the engine setting goes.
private struct EngineConfigAnswer: Decodable {
    struct Config: Decodable {
        var engine: String?
    }

    var config: Config
}

/// The build engines `api engines` answered, by id: the picker's choices and
/// the label of a game's engine badge on its sheet.
@MainActor
final class EngineCatalog: ObservableObject {
    @Published var entries: [EngineEntry] = []

    /// The engine ID's name for the player, or the id itself until the list
    /// is read.
    func label(_ id: String) -> String {
        entries.first { $0.id == id }?.label ?? id
    }

    func load(_ engine: Engine?) async {
        entries = (try? await engine?.engines().engines) ?? []
    }
}
