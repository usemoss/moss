// An `any` index signature, unlike `unknown`, also accepts values whose types are interfaces.
/* eslint-disable @typescript-eslint/no-explicit-any */

/** A message of the conversation, such as `{ role: "user", content: "Hi" }`. */
export interface EasyInputMessage {
  type?: "message";
  role: "user" | "assistant" | "system" | "developer";
  /** Text, or a list of parts such as `{ type: "input_text", text }`. */
  content: string | { type: string; [key: string]: any }[];
  [key: string]: any;
}

/** The result of a {@link ResponseFunctionToolCall}, for the `input` of the next request. */
export interface FunctionCallOutput {
  type: "function_call_output";
  /** The `call_id` of the call. */
  call_id: string;
  /** Text, or a list of parts such as `{ type: "input_text", text }`. */
  output: string | { type: string; [key: string]: any }[];
  [key: string]: any;
}

/**
 * An item of `input`: a message, the result of a function call,
 * or an item of an earlier response's `output`, sent back unchanged.
 */
export type ResponseInputItem = EasyInputMessage | FunctionCallOutput | ResponseOutputItem;

/** A function the model may call. Your code runs it and sends back the result. */
export interface FunctionTool {
  type: "function";
  name: string;
  description?: string | null;
  parameters?: Record<string, unknown> | null;
  strict?: boolean | null;
}

/** An MCP server the gateway calls for the model during the turn. */
export interface McpServer {
  /** Marks this `tools` entry as an MCP server. */
  type: "mcp";
  /** The server's label, unique in the request. */
  server_label: string;
  /** The server's https URL. */
  server_url: string;
  /** Headers for this server only, such as its `Authorization`. */
  headers?: Record<string, string>;
  /** The only tools of the server the model may call. */
  allowed_tools?: string[];
  /** `streamable_http` by default, or `sse` for an older server. */
  transport?: "streamable_http" | "sse";
}

/**
 * OpenAI's Responses parameters plus the Moss options.
 * `indexes`, `retrieve`, `cache`, `agent` and `agentVersion` travel as headers, the rest in the body
 * unchanged, including parameters this type does not name. The body always says `stream: true`.
 */
export interface ResponseCreateParamsBase {
  /** `moss` by default, Moss's own model. A vendor model such as `gpt-4o-mini` needs `apiKey`. */
  model?: string;
  /** The text to answer, or the whole conversation so far, since Moss stores none. */
  input: string | ResponseInputItem[];
  /** The system message, before `input`. */
  instructions?: string | null;
  stream?: boolean | null;
  /**
   * Moss indexes to search, none when empty. Left out, Moss searches the indexes in an
   * `X-Moss-Indexes` header, else those of `agent`, none if the agent has none, and
   * without an agent the project's default indexes.
   * Names travel in a single header, so each must be Latin-1 text with no comma.
   */
  indexes?: string[];
  /** False skips retrieval for this call. */
  retrieve?: boolean;
  /** False always asks the model instead of the gateway's reply cache. */
  cache?: boolean;
  /**
   * The name of a saved agent, sent as `X-Moss-Agent`. The agent supplies the model,
   * instructions, tools and indexes, and a `model` of `moss` defers to it. Not with `prompt`.
   */
  agent?: string;
  /** `live`, `draft` or a version number of `agent`, sent as `X-Moss-Agent-Version`. It needs `agent`. */
  agentVersion?: string | number;
  /** Functions your code runs, MCP servers the gateway calls, or any other tool object. */
  tools?: (FunctionTool | McpServer | { type: string; [key: string]: any })[];
  /** Whether and which tool the model calls, such as `{ type: "function", name }`. */
  tool_choice?: "none" | "auto" | "required" | { type: string; [key: string]: any };
  /** False asks the model for at most one tool call per response. */
  parallel_tool_calls?: boolean | null;
  /** The most tokens the response can have. A longer one ends `incomplete`. */
  max_output_tokens?: number | null;
  temperature?: number | null;
  top_p?: number | null;
  /** Such as `{ format: { type: "json_schema", name, schema } }` for structured output. */
  text?: {
    format?: { type: string; [key: string]: any };
    [key: string]: any;
  } | null;
  /** Such as `{ effort: "low" }`. */
  reasoning?: { effort?: string | null; [key: string]: any } | null;
  metadata?: Record<string, string> | null;
  user?: string;
  /** Any other OpenAI parameter. */
  [param: string]: any;
}

/** Parameters that return a {@link ResponseStream}. */
export interface ResponseCreateParamsStreaming extends ResponseCreateParamsBase {
  stream: true;
}

/** Parameters that return one {@link Response}. */
export interface ResponseCreateParamsNonStreaming extends ResponseCreateParamsBase {
  stream?: false | null;
}

/** Parameters of `responses.create`. */
export type ResponseCreateParams = ResponseCreateParamsStreaming | ResponseCreateParamsNonStreaming;

/**
 * Settings of a `MossInference` client.
 * Timeouts are in milliseconds, and `null` or `Infinity` removes the limit.
 */
export interface MossInferenceOptions {
  /**
   * Your own OpenAI, Anthropic or Google key, for a vendor model such as `gpt-4o-mini`.
   * `moss` ignores it, and a vendor model without one is refused. A call's `apiKey` wins.
   * Used by `responses` only: tasks never send it.
   */
  apiKey?: string;
  /** The limit for each whole call, streaming included. None by default. */
  timeout?: number | null;
  /**
   * The longest wait for response headers or for more of the body. 120 000 by default.
   * Node's fetch also ends a silence of 300 000, unless its global dispatcher allows more.
   */
  idleTimeout?: number | null;
  /**
   * Retries before the stream starts, 2 by default and 0 for none.
   * A failed connection or a 408, 409, 429 or 5xx response is retried.
   */
  maxRetries?: number;
  /**
   * Headers sent on every call, except an Idempotency-Key, which is left out.
   * Host, Content-Length and Transfer-Encoding are an error.
   */
  headers?: Record<string, string>;
}

/** Per-call settings that never reach the request body. */
export interface InferenceRequestOptions {
  /** Replaces the client's `apiKey` for this call. An empty string is an error. */
  apiKey?: string;
  /** Aborts the call. */
  signal?: AbortSignal;
  /** Replaces the client's `timeout` for this call. */
  timeout?: number | null;
  /** Replaces the client's `idleTimeout` for this call. */
  idleTimeout?: number | null;
  /** Replaces the client's `maxRetries` for this call. */
  maxRetries?: number;
  /**
   * Headers for this call, over the client's.
   * The SDK's own headers win over both, and Host,
   * Content-Length and Transfer-Encoding are an error.
   * An Idempotency-Key counts only on a call that creates a task.
   */
  headers?: Record<string, string>;
}

/** Token counts for one call, with every field the gateway sent, such as `moss`. */
export interface ResponseUsage {
  input_tokens: number;
  input_tokens_details: { cached_tokens: number; [key: string]: any };
  output_tokens: number;
  output_tokens_details: { reasoning_tokens: number; [key: string]: any };
  total_tokens: number;
  [key: string]: any;
}

/** The text of a message, with its annotations. */
export interface ResponseOutputText {
  type: "output_text";
  text: string;
  annotations: any[];
  [key: string]: any;
}

/** A message of the model, an item of `output`. */
export interface ResponseOutputMessage {
  type: "message";
  id: string;
  role: "assistant";
  status: "in_progress" | "completed" | "incomplete";
  content: ResponseOutputText[];
  [key: string]: any;
}

/**
 * A call of one of your function tools, an item of `output`.
 * Fields the model adds, such as Gemini's `extra_content`, stay on the object,
 * so it goes back into `input` unchanged, before its {@link FunctionCallOutput}.
 */
export interface ResponseFunctionToolCall {
  type: "function_call";
  id: string;
  /** The id its {@link FunctionCallOutput} names. */
  call_id: string;
  name: string;
  /** The arguments as JSON text. */
  arguments: string;
  status: "in_progress" | "completed" | "incomplete";
  [key: string]: any;
}

/**
 * A call that the gateway ran on one of your MCP servers, an item of `output`.
 * Sent back in `input` with the rest of `output`, it gives the model the tool's earlier result.
 */
export interface McpCall {
  type: "mcp_call";
  id: string;
  /** The label of the MCP server, as sent in `tools`. */
  server_label: string;
  /** The tool's name on its server. */
  name: string;
  /** The arguments as JSON text. */
  arguments: string;
  /** The tool's result, cut when long, once it succeeded. */
  output?: string | null;
  /** What failed, once the tool failed. */
  error?: { type: string; [key: string]: any } | null;
  status: "in_progress" | "completed" | "failed";
  /** How long the call took in milliseconds, once it ended. */
  duration_ms?: number;
  [key: string]: any;
}

/** The reasoning of a reasoning model, an item of `output`, kept as the gateway sent it. */
export interface ResponseReasoningItem {
  type: "reasoning";
  id: string;
  [key: string]: any;
}

/** An item of `output`. An item of another type comes as the gateway sent it. */
export type ResponseOutputItem =
  ResponseOutputMessage | ResponseFunctionToolCall | McpCall | ResponseReasoningItem;

/**
 * A response, the JSON the gateway sent, plus `output_text`.
 * `JSON.stringify` keeps `output_text` and leaves out `requestId`.
 * A call without `stream: true`, and `finalResponse()`, return the one of the last event.
 */
export interface Response {
  /** Such as `resp_...`. */
  id: string;
  object: "response";
  /** In seconds since the epoch. */
  created_at: number;
  /** `incomplete` when `max_output_tokens` or a content filter cut the response. */
  status: "completed" | "incomplete" | "failed" | "in_progress" | (string & {});
  model: string;
  output: ResponseOutputItem[];
  /** The text of every `output_text` part of every message in `output`, joined. */
  output_text: string;
  usage: ResponseUsage | null;
  error: { code: string; message: string; [key: string]: any } | null;
  incomplete_details: {
    reason: "max_output_tokens" | "content_filter" | (string & {});
  } | null;
  instructions: string | null;
  metadata: Record<string, string> | null;
  /** The `X-Moss-Request-Id` of the HTTP response. */
  readonly requestId?: string;
  /** The other request fields the gateway repeats, such as `temperature`. */
  [key: string]: any;
}

/**
 * One event of a streamed response, the JSON the gateway sent.
 * Each type sets its own fields, such as `delta` on `response.output_text.delta`,
 * `item` on `response.output_item.added` and `.done`, and `response` on
 * `response.created`, `response.completed` and `response.incomplete`.
 */
export interface ResponseStreamEvent {
  type: string;
  sequence_number?: number;
  response?: Response;
  output_index?: number;
  item_id?: string;
  item?: ResponseOutputItem;
  content_index?: number;
  delta?: string;
  text?: string;
  arguments?: string;
  [key: string]: any;
}

/** Where a task runs. A browser is the only environment for now. */
export interface TaskEnvironment {
  type: "browser";
  /** The page the browser opens first. */
  start_url?: string;
  /** True asks for `live_url`, a link to watch the browser while the task runs. */
  live_view?: boolean;
}

/** The limits of a task. The gateway sets the ones a request leaves out. */
export interface TaskLimits {
  /** The longest the task may run, in seconds. */
  max_runtime_seconds?: number;
  /** The most the task may spend, in US dollars. */
  max_cost_usd?: number;
}

/**
 * The stored script a task runs before its agent. The agent takes over when the script
 * keeps failing, and `script` on the {@link Task} says which of them reached the goal.
 */
export interface TaskScriptParams {
  /** The id that `scripts.create` gave, such as `scr_...`. */
  id: string;
  /** How many times a failing script runs again. The gateway uses 2 when it is left out. */
  retries?: number;
  /** The environment variables the script reads its inputs from. */
  env?: Record<string, string>;
  /** Set false to never fall back to the agent: a failing script then fails the task with `script_failed`. Default true. */
  fallback?: boolean;
}

/**
 * The parameters of `tasks.create`, sent as the JSON body unchanged.
 * The gateway fills in what is left out, such as the model and the limits,
 * and refuses a field it does not know with `invalid_request_error`.
 */
export interface TaskCreateParams {
  /** What the agent should do, in plain words. Pass `goal` or `script`, not both. */
  goal?: string;
  environment: TaskEnvironment;
  /** A JSON Schema for `result.output`. The gateway checks the answer against it. */
  output_schema?: Record<string, unknown>;
  limits?: TaskLimits;
  /** A model name of the Moss catalog. The gateway picks one when it is left out. */
  model?: string;
  effort?: "low" | "medium" | "high";
  /** Your own data, sent back with the task. */
  metadata?: Record<string, unknown>;
  /**
   * True keeps the task's content only while it runs and for about an hour after it ends,
   * so `wait` or `retrieve` can collect the answer, and stores no trace, screenshots or files.
   * Then the gateway blanks the content; see `content_deleted_at` on {@link Task}.
   * Only an organization on the enterprise plan may ask: elsewhere the create rejects
   * with a 400 `zero_data_retention_not_enabled`, while false or nothing is fine anywhere.
   */
  zero_data_retention?: boolean;
  /** A stored script to run before the agent. */
  script?: TaskScriptParams;
}

/** The state of a task. It ends `completed`, `failed` or `cancelled`. */
export type TaskStatus =
  "queued" | "running" | "completed" | "failed" | "cancelled" | (string & {});

/** The agent's answer, where `output` is the JSON object that `output_schema` asked for. */
export interface TaskResult<Output = unknown> {
  output_text: string;
  output: Output | null;
  [key: string]: any;
}

/** How the answer was checked: by the agent itself, or against `output_schema`. */
export interface TaskVerification {
  method: "agent_reported" | "output_schema" | (string & {});
  /** False when the answer does not match `output_schema`, null when only the agent checked it. */
  passed: boolean | null;
  /** What does not match, when `passed` is false. */
  problems?: string[];
  [key: string]: any;
}

/** What a task used, with every field the gateway sends, such as `browser_minutes`. */
export interface TaskUsage {
  model_calls: number;
  input_tokens: number;
  cached_input_tokens: number;
  output_tokens: number;
  cost_usd: number;
  [key: string]: any;
}

/** Why a task failed, such as `time_limit` or `budget_exceeded`. */
export interface TaskError {
  code: string;
  message: string;
  [key: string]: any;
}

/** The script of a task. */
export interface TaskScript {
  id: string;
  /** `script` when the script reached the goal, `agent` when the agent took over. */
  ran_by: "script" | "agent" | (string & {}) | null;
  /** True when the agent's corrected script replaced the stored one. */
  updated: boolean;
  [key: string]: any;
}

/**
 * A task, the JSON the gateway sent. `Output` types `result.output`.
 * The SDK does not check it: `verification` says whether it matched `output_schema`.
 */
export interface Task<Output = unknown> {
  /** Such as `task_...`. */
  id: string;
  object: "task";
  status: TaskStatus;
  goal: string;
  environment: TaskEnvironment;
  output_schema: Record<string, unknown> | null;
  /** The limits the task runs with, the gateway's own where the request left one out. */
  limits: TaskLimits;
  model: string;
  effort: string | null;
  metadata: Record<string, unknown> | null;
  /** The answer once the task ends. A failed or cancelled task can have one too. */
  result: TaskResult<Output> | null;
  verification: TaskVerification | null;
  usage: TaskUsage | null;
  error: TaskError | null;
  /** True once `tasks.trace` has the agent's record. */
  trace_available: boolean;
  /** A link to watch the browser while the task runs, with `live_view`. */
  live_url?: string | null;
  /** True while a cancel waits for a running task to stop. */
  cancel_requested: boolean;
  /** ISO 8601 times. */
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
  /**
   * When the gateway removes the trace and files, 7 days after the task ends.
   * Null for a task with `zero_data_retention`, which has none.
   */
  files_expire_at?: string | null;
  /** True for a task created with `zero_data_retention`. */
  zero_data_retention?: boolean;
  /**
   * When the gateway blanks the content of a task with `zero_data_retention`,
   * about an hour after it ends. Null before it ends, and for other tasks.
   */
  content_expires_at?: string | null;
  /**
   * When the gateway blanked the content. Null while the content is there. Blanked, `goal`
   * is empty, `output_schema`, `metadata`, `result` and `verification` are null, `error`
   * keeps its `code` with an empty `message`, and the id, status, times, model, limits
   * and usage stay.
   */
  content_deleted_at?: string | null;
  /** The script the task ran first, for a task created with `script`. */
  script?: TaskScript | null;
  [key: string]: any;
}

/** A stored Playwright script that a task can run before its agent, the JSON the gateway sent. */
export interface Script {
  /** Such as `scr_...`. */
  id: string;
  name: string;
  /** Which the gateway reads from the source. */
  language: "python" | "node" | (string & {});
  /** 1 for a new script, and one more after each update. */
  version: number;
  /** The source, which `scripts.retrieve` returns. */
  source?: string;
  /** The source before the last update, which `scripts.retrieve` returns. */
  previous_source?: string | null;
  /** The id of the task whose agent last rewrote the script. */
  updated_by_task?: string | null;
  [key: string]: any;
}

/** The parameters of `scripts.create`, sent as the JSON body unchanged. */
export interface ScriptCreateParams {
  name: string;
  /** The source of one Playwright file, in Python, JavaScript or TypeScript. */
  source: string;
}

/** The parameters of `scripts.list`, sent as the query. */
export interface ScriptListParams {
  /** The scripts of a page, 1 to 100, and 20 when left out. */
  limit?: number;
  /** The `last_id` of the page before, for the page that follows it. */
  after?: string;
}

/** A page of a project's scripts, newest first, each without its source. */
export interface ScriptList {
  object: "list";
  data: Script[];
  first_id: string | null;
  /** The `after` of the next page. */
  last_id: string | null;
  /** True when more scripts follow the page. */
  has_more: boolean;
  /** The number of the project's scripts, across all pages. */
  total: number;
  [key: string]: any;
}

/** The parameters of `scripts.update`, sent as the JSON body unchanged. */
export interface ScriptUpdateParams {
  source: string;
}

/** A file of a task, such as a screenshot. */
export interface TaskFile {
  /** The path for `tasks.files.content`, such as `screenshots/step-1.png`. */
  path: string;
  /** The size in bytes. */
  bytes: number;
  [key: string]: any;
}

/** The files of a task. */
export interface TaskFileList {
  object: "list";
  data: TaskFile[];
  [key: string]: any;
}

/** The bytes of a task's file and their media type. The SDK never opens or renders a file. */
export interface TaskFileContent {
  data: Uint8Array;
  /** The `Content-Type` the gateway sent, `application/octet-stream` when it sent none. */
  contentType: string;
}

/** Per-call settings of a Tasks API call that is not a create, which sends no provider key. */
export type TaskRequestOptions = Omit<InferenceRequestOptions, "apiKey">;

/** Settings of `tasks.create`. Only its own `apiKey` goes as `X-Moss-Provider-Key`. */
export interface TaskCreateOptions extends TaskRequestOptions {
  /**
   * The provider key for the task's model calls. The client's `apiKey` is never used for tasks.
   * An empty string is an error.
   */
  apiKey?: string;
}

/**
 * Settings of `tasks.wait` and `tasks.run`. Every request takes the others,
 * with the client's `timeout` for each one.
 */
export interface TaskWaitOptions extends Omit<TaskRequestOptions, "timeout"> {
  /** The longest the whole wait may take, in milliseconds. None by default. */
  timeout?: number | null;
  /** The pause between polls in milliseconds, 2000 by default. */
  pollInterval?: number;
}

/** Settings of `tasks.run`: those of `wait`, and the `apiKey` of the create. */
export interface TaskRunOptions extends TaskWaitOptions {
  /**
   * The provider key for the task's model calls. The client's `apiKey` is never used for tasks.
   * An empty string is an error.
   */
  apiKey?: string;
}
