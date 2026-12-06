//
//  Engines.swift
//  Cartouche Builder
//
//  The build engines as the engine answers them: `api engines` gives the
//  registry of cartouche_builder/engines.py (its list_engines()), and the
//  settings' engine picker lists what comes here, without naming an engine
//  in the app, so a new one appears without a change to it.
//

import Foundation

/// The build engines the engine's registry knows (`api engines`, engines.py's
/// list_engines()).
public struct EnginesAnswer: Codable, Equatable {
    public var engines: [EngineEntry]
}

/// One build engine: its id (the settings' engine value, and the catalog
/// table's), and its name for the player.
public struct EngineEntry: Codable, Equatable, Identifiable {
    public var id: String
    public var label: String
    public var platforms: [String]?
    public var supportsValidate: Bool?

    enum CodingKeys: String, CodingKey {
        case id, label, platforms
        case supportsValidate = "supports_validate"
    }
}
