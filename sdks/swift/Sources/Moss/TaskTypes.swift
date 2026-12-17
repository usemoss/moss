import Foundation

/// Where a task runs. A browser is the only environment for now.
public struct TaskEnvironment: Sendable, Hashable {
    /// The environment as JSON, as sent or as the gateway sent it.
    public let raw: [String: JSONValue]
    /// `browser`.
    public var type: String { raw["type"]?.string ?? "" }
    /// The page the browser opens first.
    public var startURL: String? { raw["start_url"]?.string }
    /// Whether the task has a `liveURL` to watch the browser while it runs.
    public var liveView: Bool? { raw["live_view"]?.bool }

    init(raw: [String: JSONValue]) { self.raw = raw }

    /// A browser that opens `startURL` first. `liveView` asks for a `liveURL` to watch it while the task runs.
    public static func browser(startURL: String? = nil, liveView: Bool? = nil) -> TaskEnvironment {
        var raw: [String: JSONValue] = ["type": "browser"]
        raw["start_url"] = startURL.map(JSONValue.string)
        raw["live_view"] = liveView.map(JSONValue.bool)
        return TaskEnvironment(raw: raw)
    }
}

/// The limits of a task. The gateway sets the ones a request leaves out.
public struct TaskLimits: Sendable, Hashable {
    /// The limits as JSON, as sent or as the gateway sent them.
    public let raw: [String: JSONValue]
    /// The longest the task may run, in seconds.
    public var maxRuntimeSeconds: TimeInterval? { raw["max_runtime_seconds"]?.double }
    /// The most the task may spend, in US dollars.
    public var maxCostUSD: Double? { raw["max_cost_usd"]?.double }

    init(raw: [String: JSONValue]) { self.raw = raw }

    /// Holds the limits given. A limit left out is not sent.
    public init(maxRuntimeSeconds: TimeInterval? = nil, maxCostUSD: Double? = nil) {
        var raw: [String: JSONValue] = [:]
        raw["max_runtime_seconds"] = maxRuntimeSeconds.map(JSONValue.double)
        raw["max_cost_usd"] = maxCostUSD.map(JSONValue.double)
        self.raw = raw
    }
}

/// How hard the agent works on a task.
public enum TaskEffort: String, Sendable, Hashable {
    case low, medium, high
}

/// The stored script a task runs before its agent, by the `id` that `scripts.create` gave.
/// The agent takes over when the script keeps failing, and the task's `script` says which of them reached the goal.
public struct TaskScriptParams: Sendable, Hashable {
    /// Such as `scr_...`.
    public var id: String
    /// How many times a failing script runs again. The gateway uses 2 when it is `nil`.
    public var retries: Int?
    /// The environment variables the script reads its inputs from.
    public var env: [String: String]?
    /// Set `false` to never fall back to the agent: a failing script then fails the task with `script_failed`. The gateway uses `true` when it is `nil`.
    public var fallback: Bool?

    public init(id: String, retries: Int? = nil, env: [String: String]? = nil, fallback: Bool? = nil) {
        self.id = id
        self.retries = retries
        self.env = env
        self.fallback = fallback
    }

    var json: JSONValue {
        var raw: [String: JSONValue] = ["id": .string(id)]
        raw["retries"] = retries.map(JSONValue.int)
        raw["env"] = env.map { .object($0.mapValues(JSONValue.string)) }
        raw["fallback"] = fallback.map(JSONValue.bool)
        return .object(raw)
    }
}

/// A task, as the gateway sent it.
///
/// `status` is `queued` or `running` until it ends `completed`, `failed` or `cancelled`,
/// or it is a status that a newer gateway adds. The SDK does not check `result`: `verification`
/// says whether it matched `outputSchema`. `raw` is the task as it came, with the fields these properties leave out.
/// Swift's concurrency type is `Task`, so this one is `MossTask`.
public struct MossTask: Sendable, Hashable {
    /// The task object as the gateway sent it.
    public let raw: [String: JSONValue]
    /// Such as `task_...`.
    public var id: String { raw["id"]?.string ?? "" }
    /// `task`.
    public var object: String { raw["object"]?.string ?? "" }
    /// `queued`, `running`, `completed`, `failed` or `cancelled`.
    public var status: String { raw["status"]?.string ?? "" }
    /// What the agent should do, in plain words.
    public var goal: String { raw["goal"]?.string ?? "" }
    /// Where the task runs.
    public var environment: TaskEnvironment { TaskEnvironment(raw: raw["environment"]?.object ?? [:]) }
    /// The JSON Schema that `result.output` should match, when the task has one.
    public var outputSchema: [String: JSONValue]? { raw["output_schema"]?.object }
    /// The limits the task runs with, the gateway's own where the request left one out.
    public var limits: TaskLimits { TaskLimits(raw: raw["limits"]?.object ?? [:]) }
    /// The model of the Moss catalog that runs the task.
    public var model: String? { raw["model"]?.string }
    /// `low`, `medium` or `high`.
    public var effort: String? { raw["effort"]?.string }
    /// Your own data, sent back as given.
    public var metadata: [String: JSONValue]? { raw["metadata"]?.object }
    /// The answer once the task ends. A failed or cancelled task can have one too.
    public var result: TaskResult? { raw["result"]?.object.map(TaskResult.init(raw:)) }
    /// How the answer was checked, once it was.
    public var verification: TaskVerification? { raw["verification"]?.object.map(TaskVerification.init(raw:)) }
    /// What the task used so far.
    public var usage: TaskUsage? { raw["usage"]?.object.map(TaskUsage.init(raw:)) }
    /// Why the task failed, once it did.
    public var error: TaskError? { raw["error"]?.object.map(TaskError.init(raw:)) }
    /// Whether `tasks.trace` has the agent's record.
    public var traceAvailable: Bool { raw["trace_available"]?.bool ?? false }
    /// A link to watch the browser while the task runs, with `liveView`.
    public var liveURL: String? { raw["live_url"]?.string }
    /// Whether a cancel waits for the running task to stop.
    public var cancelRequested: Bool { raw["cancel_requested"]?.bool ?? false }
    /// When the task was queued, as ISO 8601 text.
    public var createdAt: String? { raw["created_at"]?.string }
    /// When the task started to run, as ISO 8601 text.
    public var startedAt: String? { raw["started_at"]?.string }
    /// When the task ended, as ISO 8601 text.
    public var finishedAt: String? { raw["finished_at"]?.string }
    /// When the gateway removes the trace and files, 7 days after the task ends, as ISO 8601 text.
    /// `nil` before, and always for a task with `zeroDataRetention`, which has none.
    public var filesExpireAt: String? { raw["files_expire_at"]?.string }
    /// Whether the task was created with `zeroDataRetention`.
    public var zeroDataRetention: Bool { raw["zero_data_retention"]?.bool ?? false }
    /// When the gateway blanks the content of a task with `zeroDataRetention`,
    /// about an hour after it ends, as ISO 8601 text. `nil` before it ends, and for other tasks.
    public var contentExpiresAt: String? { raw["content_expires_at"]?.string }
    /// When the gateway blanked the content, as ISO 8601 text, or `nil` while the content is there.
    /// Blanked, `goal` is empty, `outputSchema`, `metadata`, `result` and `verification` are `nil`,
    /// `error` keeps its `code` with an empty `message`, and the id, status, times, model, limits and usage stay.
    public var contentDeletedAt: String? { raw["content_deleted_at"]?.string }
    /// The script the task ran first, for a task created with `script`.
    public var script: TaskScript? { raw["script"]?.object.map(TaskScript.init(raw:)) }
}

/// The script of a task.
public struct TaskScript: Sendable, Hashable {
    /// The script as the gateway sent it with the task.
    public let raw: [String: JSONValue]
    /// Such as `scr_...`.
    public var id: String { raw["id"]?.string ?? "" }
    /// `script` when the script reached the goal, `agent` when the agent took over, and `nil` before.
    public var ranBy: String? { raw["ran_by"]?.string }
    /// Whether the agent's corrected script replaced the stored one.
    public var updated: Bool { raw["updated"]?.bool ?? false }
}

/// A stored Playwright script that a task can run before its agent.
public struct Script: Sendable, Hashable {
    /// The script as the gateway sent it.
    public let raw: [String: JSONValue]
    /// Such as `scr_...`.
    public var id: String { raw["id"]?.string ?? "" }
    /// The name it was created with.
    public var name: String { raw["name"]?.string ?? "" }
    /// `python` or `node`, which the gateway reads from the source.
    public var language: String { raw["language"]?.string ?? "" }
    /// 1 for a new script, and one more after each update.
    public var version: Int { raw["version"]?.int ?? 0 }
    /// The source, which `scripts.retrieve` returns.
    public var source: String? { raw["source"]?.string }
    /// The source before the last update, which `scripts.retrieve` returns.
    public var previousSource: String? { raw["previous_source"]?.string }
    /// The id of the task whose agent last rewrote the script.
    public var updatedByTask: String? { raw["updated_by_task"]?.string }
}

/// A page of a project's scripts, newest first, each without its source.
public struct ScriptList: Sendable, Hashable {
    /// The page as the gateway sent it.
    public let raw: [String: JSONValue]
    /// `list`.
    public var object: String { raw["object"]?.string ?? "" }
    /// The scripts of the page.
    public var data: [Script] { (raw["data"]?.array ?? []).compactMap { $0.object.map(Script.init(raw:)) } }
    /// The id of the first script of the page, or `nil` when it is empty.
    public var firstId: String? { raw["first_id"]?.string }
    /// The id of the last one, which is the `after` of the next page.
    public var lastId: String? { raw["last_id"]?.string }
    /// Whether more scripts follow the page.
    public var hasMore: Bool { raw["has_more"]?.bool ?? false }
    /// The number of the project's scripts, across all pages.
    public var total: Int { raw["total"]?.int ?? 0 }
}

/// The agent's answer, with `output` as the JSON that `outputSchema` asked for.
public struct TaskResult: Sendable, Hashable {
    /// The result as the gateway sent it.
    public let raw: [String: JSONValue]
    /// The answer as text.
    public var outputText: String { raw["output_text"]?.string ?? "" }
    /// The answer as JSON, or `nil` when there is none.
    public var output: JSONValue? {
        guard let output = raw["output"], output != .null else { return nil }
        return output
    }

    /// `output` decoded as `type`, or `nil` when there is none.
    /// The SDK does not check it, so this throws the decoder's error when it does not fit.
    public func decodeOutput<Output: Decodable>(_ type: Output.Type, using decoder: JSONDecoder = JSONDecoder()) throws -> Output? {
        guard let output else { return nil }
        return try decoder.decode(type, from: JSONEncoder().encode(output))
    }
}

/// How the answer was checked: by the agent itself, or against `outputSchema`.
public struct TaskVerification: Sendable, Hashable {
    /// The verification as the gateway sent it.
    public let raw: [String: JSONValue]
    /// `agent_reported` or `output_schema`.
    public var method: String { raw["method"]?.string ?? "" }
    /// `false` when the answer does not match `outputSchema`, `nil` when only the agent checked it.
    public var passed: Bool? { raw["passed"]?.bool }
    /// What does not match, when `passed` is `false`.
    public var problems: [String]? { raw["problems"]?.array?.compactMap(\.string) }
}

/// What a task used. `raw` holds every field the gateway sent, such as `steps` and `browser_minutes`.
public struct TaskUsage: Sendable, Hashable {
    /// The usage as the gateway sent it.
    public let raw: [String: JSONValue]
    /// The calls to the model.
    public var modelCalls: Int { raw["model_calls"]?.int ?? 0 }
    /// The tokens of the prompts.
    public var inputTokens: Int { raw["input_tokens"]?.int ?? 0 }
    /// The input tokens the provider read from its cache.
    public var cachedInputTokens: Int { raw["cached_input_tokens"]?.int ?? 0 }
    /// The tokens the model wrote.
    public var outputTokens: Int { raw["output_tokens"]?.int ?? 0 }
    /// What the task cost, in US dollars.
    public var costUSD: Double { raw["cost_usd"]?.double ?? 0 }
}

/// Why a task failed, with a `code` such as `time_limit` or `budget_exceeded`.
public struct TaskError: Sendable, Hashable {
    /// The error as the gateway sent it.
    public let raw: [String: JSONValue]
    /// Such as `time_limit` or `budget_exceeded`.
    public var code: String { raw["code"]?.string ?? "" }
    /// What went wrong, in plain words.
    public var message: String { raw["message"]?.string ?? "" }
}

/// A file of a task, such as a screenshot.
public struct TaskFile: Sendable, Hashable {
    /// The file as the gateway sent it.
    public let raw: [String: JSONValue]
    /// The path for `tasks.files.content`, such as `screenshots/step-1.png`.
    public var path: String { raw["path"]?.string ?? "" }
    /// The size in bytes.
    public var bytes: Int { raw["bytes"]?.int ?? 0 }
}

/// The files of a task.
public struct TaskFileList: Sendable, Hashable {
    /// The list as the gateway sent it.
    public let raw: [String: JSONValue]
    /// `list`.
    public var object: String { raw["object"]?.string ?? "" }
    /// The files, each with the `path` that `tasks.files.content` takes.
    public var data: [TaskFile] { (raw["data"]?.array ?? []).compactMap { $0.object.map(TaskFile.init(raw:)) } }
}

/// The bytes of a task's file and their media type. The SDK never opens or renders a file.
public struct TaskFileContent: Sendable, Hashable {
    /// The bytes of the file.
    public let data: Data
    /// The `Content-Type` the gateway sent, `application/octet-stream` when it sent none.
    public let contentType: String
}
