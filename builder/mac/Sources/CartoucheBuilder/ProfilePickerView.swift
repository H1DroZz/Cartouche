//
//  ProfilePickerView.swift
//  Cartouche Builder
//
//  One game's performance profile: the picker that lists the register —
//  "nxnative (default)" first, then the profiles of catalog/profiles.json —
//  and keeps the choice through the engine. Nothing is hardcoded here: the
//  list and the game's current profile come from the engine's `api profiles`
//  (cartouche_builder/profiles.py: list_profiles, describe), and the choice
//  goes back through `api profiles --set <title ID> <profile id>`, which
//  answers the game's describe again.
//
//  The game's sheet opens this in a sheet (ProfilePickerButton), where the
//  orchestrator wires it.
//

import BuilderKit
import SwiftUI


/// The picker of TITLE_ID's performance profile, in a sheet over the game's.
struct ProfilePickerView: View {
    let titleId: String
    @EnvironmentObject private var model: AppModel
    @Environment(\.dismiss) private var dismiss
    @State private var entries: [ProfileEntry] = []
    @State private var answer: ProfileAnswer?
    @State private var choosing = false

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            Text(tr("profiles.pickerTitle", "Performance profile"))
                .font(.title2.bold())
            Text(tr("profiles.pickerExplain", "How this game is built: nxnative's own profile, or one of Cartouche's that tunes the game for performance. The choice is kept for its next builds."))
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            Picker(tr("profiles.profile", "Profile"), selection: Binding(get: { answer?.profile ?? "" }, set: choose)) {
                ForEach(entries) { entry in
                    Text(name(of: entry)).tag(entry.id)
                }
            }
            .disabled(entries.isEmpty || choosing)
            if let note = answer?.note { Text(note).foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true) }
            if let warning = answer?.warning { Text(warning).foregroundStyle(.red).fixedSize(horizontal: false, vertical: true) }
            HStack {
                Spacer()
                Button(tr("common.close", "Close")) { dismiss() }
                    .keyboardShortcut(.defaultAction)
            }
        }
        .padding(24)
        .frame(width: 480)
        .task { await load() }
    }

    /// The name a row shows: the register's label, and "(default)" on the one
    /// that is no overlay, nxnative's own profile.
    private func name(of entry: ProfileEntry) -> String {
        entry.isDefault ? trf("profiles.defaultName", "%@ (default)", "\(entry.label)") : entry.label
    }

    private func load() async {
        guard let engine = model.engine else { return }
        do {
            entries = try await engine.api(ProfilesAnswer.self, ["profiles"]).profiles
            answer = try await engine.api(ProfileAnswer.self, ["profiles", titleId])
        } catch {
            model.show(error, origin: "profiles")
        }
    }

    /// Keeps PROFILE_ID for the game through the engine, then reads the
    /// game's answer again.
    private func choose(_ profileId: String) {
        guard let engine = model.engine, profileId != answer?.profile else { return }
        choosing = true
        Task {
            defer { choosing = false }
            do {
                answer = try await engine.api(ProfileAnswer.self, ["profiles", "--set", titleId, profileId])
            } catch {
                model.show(error, origin: "profiles")
                answer = try? await engine.api(ProfileAnswer.self, ["profiles", titleId])
            }
        }
    }
}

/// A button that opens the game's profile picker in a sheet.
struct ProfilePickerButton: View {
    let titleId: String
    let title: String
    @State private var showing = false

    init(_ title: String, titleId: String) {
        self.title = title
        self.titleId = titleId
    }

    var body: some View {
        Button(title) { showing = true }
            .sheet(isPresented: $showing) {
                ProfilePickerView(titleId: titleId)
            }
    }
}
