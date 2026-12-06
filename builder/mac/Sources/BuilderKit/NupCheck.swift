//
//  NupCheck.swift
//  Cartouche on the Mac
//
//  A Switch 2 game's NUP, read whole by the engine in the background before
//  it is built (cartouche_builder/checks.py, decision 202): nxnative's
//  pack_nup.py --verify checks each of its files against its size and
//  SHA-256. A NUP found damaged is no longer built until it changes; the
//  library and the game's sheet say so, the iPhone reads it as a failure in
//  the Mac's words (BridgeBuilds.swift), and the measurements learn it once
//  (builder.skipped, cause damaged, at the step "check"): the numbers, never
//  a name or a path.
//

import Foundation

/// One integrity warning of a NUP's check, as the engine answers them
/// (force.py, `api nup-warnings`): damaged files of the NUP, its container
/// cut short, or a check that could not tell. Listed by the "Build anyway"
/// sheet before a forced build packs them as they are (--allow-damaged).
public struct NupWarning: Codable, Equatable, Identifiable {
    public var id: String { kind }
    /// "files", "container" or "unknown".
    public var kind: String
    public var files: Int
    public var damaged: Int

    enum CodingKeys: String, CodingKey { case kind, files, damaged }

    public init(kind: String, files: Int = 0, damaged: Int = 0) {
        self.kind = kind
        self.files = files
        self.damaged = damaged
    }

    /// The warning in the player's words.
    public var text: String {
        switch kind {
        case "files": return trf("force.warning_files", "%@ of its %@ files are not the ones its NUP says it holds", "\(damaged)", "\(files)")
        case "container": return tr("force.warning_container", "Its NUP is cut short, or its table of contents does not match it (copied or downloaded partly?)")
        default: return tr("force.warning_unknown", "Its NUP could not be checked (its log says why)")
        }
    }
}

/// The answer of `api nup-warnings <title ID>`: a NUP check's state and its
/// warnings, as the "Build anyway" sheet lists them before a forced build.
public struct NupWarnings: Codable, Equatable {
    public var titleID: String
    public var kind: String
    public var state: String
    public var files: Int
    public var damaged: Int
    public var warnings: [NupWarning]
    public var log: String?
    public var key: String?
    public var at: String?
    public var commit: String?

    enum CodingKeys: String, CodingKey {
        case kind, state, files, damaged, warnings, log, key, at, commit
        case titleID = "title_id"
    }
}

public struct NupCheck: Codable, Equatable {
    public enum State: String, Codable {
        /// To be read, or being read now.
        case waiting, checking
        /// Every file matches; some do not, or the container itself is cut
        /// short; the check could not tell (tried again later).
        case sound, damaged, unknown

        public init(from decoder: Decoder) throws {
            self = State(rawValue: try decoder.singleValueContainer().decode(String.self)) ?? .unknown
        }
    }

    public var state: State
    /// How many files the NUP holds, and how many of them are damaged: 0
    /// for a container cut short, which nxnative reads none of.
    public var files: Int
    public var damaged: Int
    /// The integrity warnings a forced build lists before it packs the
    /// damaged files as they are (force.py); empty when sound or not checked.
    public var warnings: [NupWarning]
    /// When it was checked ("" while it never was), with which nxnative.
    public var at: String?
    public var commit: String?
    /// What nxnative said, for the player.
    public var log: String?
    /// The check's name, which says neither the file's name nor its path.
    public var key: String?

    public init(state: State, files: Int = 0, damaged: Int = 0, at: String? = nil, commit: String? = nil, log: String? = nil, key: String? = nil,
                warnings: [NupWarning] = []) {
        self.state = state
        self.files = files
        self.damaged = damaged
        self.at = at
        self.commit = commit
        self.log = log
        self.key = key
        self.warnings = warnings
    }

    enum CodingKeys: String, CodingKey { case state, files, damaged, warnings, at, commit, log, key }

    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        state = try c.decodeIfPresent(State.self, forKey: .state) ?? .unknown
        files = (try? c.decodeIfPresent(Int.self, forKey: .files)) ?? 0
        damaged = (try? c.decodeIfPresent(Int.self, forKey: .damaged)) ?? 0
        warnings = (try? c.decodeIfPresent([NupWarning].self, forKey: .warnings)) ?? []
        at = try? c.decodeIfPresent(String.self, forKey: .at)
        commit = try? c.decodeIfPresent(String.self, forKey: .commit)
        log = try? c.decodeIfPresent(String.self, forKey: .log)
        key = try? c.decodeIfPresent(String.self, forKey: .key)
    }

    public var date: Date? { at.flatMap { $0.isEmpty ? nil : ISODate.parse($0) } }
    /// Waiting for its check, or being read.
    public var pending: Bool { state == .waiting || state == .checking }

    /// The events for the NUPs of LIBRARY found damaged that were not told
    /// yet (SENT, by their keys): builder.skipped, its cause damaged, at the
    /// step "check", with how many files the NUP holds and how many are
    /// damaged, and the nxnative that checked it. Never a name, a message or
    /// a path.
    public static func events(_ library: Library, sent: Set<String>) -> [(key: String, event: BatchEvent)] {
        library.games.compactMap { game in
            guard let check = game.check, check.state == .damaged, let key = check.key, !key.isEmpty, !sent.contains(key) else { return nil }
            var fields: [String: TelemetryValue] = ["cause": .text("damaged"), "stage": .text("check"), "source": .text(game.kind),
                                                    "files": .count(check.files), "damagedFiles": .count(check.damaged)]
            if let commit = check.commit.flatMap(BuilderTelemetry.commit) { fields["nxnative"] = .text(commit) }
            return (key, BatchEvent("builder.skipped", game: game.titleID, fields: fields))
        }
    }
}
