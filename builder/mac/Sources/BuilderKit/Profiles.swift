//
//  Profiles.swift
//  Cartouche Builder
//
//  What `api profiles` answers (cartouche_builder/profiles.py: list_profiles,
//  describe), as the app reads them, for the engine's profiles()/profile()/
//  setProfile(_:) and the game's ProfilePickerView.
//

import Foundation

/// One profile of the register, as `api profiles` answers it.
public struct ProfileEntry: Decodable, Identifiable, Equatable {
    public let id: String
    public let label: String
    public let isDefault: Bool

    enum CodingKeys: String, CodingKey { case id, label, `default` = "default" }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = try c.decode(String.self, forKey: .id)
        label = try c.decode(String.self, forKey: .label)
        isDefault = try c.decodeIfPresent(Bool.self, forKey: .default) ?? false
    }
}

/// The register, as `api profiles` answers it.
public struct ProfilesAnswer: Decodable {
    public let profiles: [ProfileEntry]
    public let `default`: String
}

/// One game's profile, as `api profiles <title ID>` (and `--set`) answers it:
/// profiles.py's describe().
public struct ProfileAnswer: Decodable {
    public let titleId: String
    public let profile: String
    public let label: String
    public let isDefault: Bool
    public let listed: Bool
    public let overlayDir: String?
    public let overlayApplies: Bool
    public let warning: String?
    public let note: String?

    enum CodingKeys: String, CodingKey {
        case titleId = "title_id", profile, label, `default` = "default", listed,
             overlayDir = "overlay_dir", overlayApplies = "overlay_applies", warning, note
    }
}
