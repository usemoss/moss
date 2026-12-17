# Changelog

## [Unreleased]

## [1.17.0] - 2026-12-17

### Changed

- `Moss.Client.session/3` returns `{:error, %Moss.Error{code: :sessions_not_enabled}}` for a project that has Sessions turned off in the Moss portal. The message says how to enable them, and Sessions are billed per minute. Loading and querying an index outside a session are unaffected.

## [1.16.0] - 2026-12-10

### Added

- `moss-minilm-pt`, a built-in model for Brazilian and European Portuguese with 384-dimension embeddings, available to every organization. Pass it as the `model_id` of a new index, and query its indexes like those of the other built-in models. A session on one of its indexes loads the model when it opens, as for `moss-minilm` and `moss-mediumlm`.

### Changed

- **Breaking change:** `Moss.Client.session/3` returns `{:error, reason}` when the load of the cloud index of the same name fails, for example `%Moss.Error{code: :network}` when Moss cannot be reached or `:deserialization` when the index does not decode, and leaves no session process. It used to log a warning and return an empty session, which a later `Moss.Session.push_index/1` could push over the cloud index. An index that does not exist yet, or a name the cloud cannot address, still opens an empty session, and `auto_load_on_init: false` skips the load.
- A text query with `alpha` above 0 on an older index that uses a Moss model but has no model identity returns `{:error, %Moss.Error{code: :invalid_argument}}` with the message "This index cannot embed text queries until it is refreshed. Refresh it in the Moss portal, pass a query embedding, or use alpha 0 for keyword-only search." The code is the same as before, and the message still contains "cannot embed text queries" and "alpha 0". An index that holds your own vectors keeps its message.

### Deprecated

- `Moss.Inference.Tasks` and `Moss.Inference.Tasks.Files`. Use the tasks API of the Moss Python, Node.js, Android or Swift SDK. Every function works as before, and the compiler warns where one is called, which fails a build that runs `mix compile --warnings-as-errors`. `Moss.Inference.Responses` stays supported.

### Fixed

- An argument the native code cannot decode, such as `top_k: -1`, `alpha: "high"`, an embedding with `nil` in it, or a query or document text that is not valid UTF-8, returns `{:error, %Moss.Error{code: :invalid_argument}}` with a message that names it. It used to raise in the process that ran the call, so a client's index manager stopped and unloaded every index, and a session stopped and lost the documents it had not pushed. `Moss.Session.delete_docs/2`, `Moss.Session.get_docs/2`, `Moss.Client.load_indexes/3` and `Moss.Client.unload_indexes/2` can return that error too, `Moss.Client.has_index/2` returns false for a name that is not a string, and the cloud calls such as `Moss.Client.get_index/2` return the error instead of raising.
- A metadata filter nests at most 32 levels of `$and` and `$or`. A deeper one returns `{:error, %Moss.Error{code: :invalid_argument}}`, where a deeply nested filter used to overflow the native stack and stop the node.
- A `Moss.Client` or session whose project key Moss rejects no longer exchanges the key again on every telemetry flush, every 3 seconds, while it has usage to report. It tries the key again after about a minute, and after each further rejection in a row it waits twice as long, up to an hour. Until then a call that needs the key returns `{:error, %Moss.Error{code: :unauthorized}}` at once, without contacting Moss. `load_index/3`, `load_indexes/3` and opening a session still try the key, at most once every 10 seconds. A token ends the wait. Clients in one node with the same key wait together, and a client with another key, or a restarted node, tries at once.
- Telemetry that Moss refuses, for a revoked license or a token it no longer accepts, is no longer posted again every 3 seconds. A refused token is replaced once, and then the client waits from about a minute up to an hour between posts. After a license returns, queries work again once a client's telemetry is accepted.

## [1.15.0] - 2026-11-23

### Added

- `Moss.Client.new/3` takes `:keep_models`, false by default. With `keep_models: true`, a model that `load_index/3` or `load_indexes/3` opens stays loaded after the last client using it closes, so a later client of the project reuses it and loads a cached index without opening the model again, once its own grant for the same artifact arrives, until the grant it was opened under is within 30 seconds of expiring, with today's grants at most about four and a half minutes after the model was opened. A later load then fetches a new grant and opens the model again.

### Changed

- The GitHub link of the `moss_core` Hex package is usemoss/moss-core-nif, which publishes its precompiled NIFs, in place of usemoss/moss, which does not hold its source.
- A client or session that reuses an embedding model another client of the project holds, or one that `:keep_models` kept, now asks the issuer for its own grant first. That adds one round trip and still skips the decrypt and session start. A client the issuer refuses now fails to load the model instead of using one another client opened.

### Fixed

- A session keeps its saved snapshot to itself while it serves vectors from it, also after `save_to_disk/2` writes a new generation. `load_from_disk` and `save_to_disk/2` of the same session name and cache path in a second session, in this node or another process, return `{:error, %Moss.Error{code: :internal}}` with the message "The saved session snapshot is open in another session." while the first session process is alive. A save used to replace the file that held the lock, so after one save a second session could load and save the same snapshot beside the first and overwrite its saves. The lock is the file `session.lock` in the session's directory, and it holds on Windows too. Loading from a directory this process cannot write works when the snapshot already has its `session.lock`, which every save writes, and fails otherwise. A snapshot that an earlier version saved has none. Add an empty `session.lock` file to its directory, or load a copy: while nothing saves to the snapshot, copy its directory under the same name into another directory, make the copy writable by the process, and pass that other directory as the cache path. Earlier versions take no `session.lock`, so a process on one of them and a process on this version do not lock each other out. Keep every process on an earlier version stopped while a process on this version has the same cache path open.

## [1.14.0] - 2026-11-17

### Changed

- A new client loads an index from `:cache_path` in about one round trip to the Moss cloud when an earlier client of the same project in the process still holds its embedding model. Clients in one process share the project's token, their connections to the cloud and each loaded embedding model, and every load still checks the cloud version of the index. Closing the last client that uses a model frees it at once, so a client created after that fetches a new grant and opens the model again. A cached `load_index/3` also asks for the index metadata and its model provenance at once. From Europe, about 130 ms from the Moss cloud, a cached 960-document index loaded in a new client that found its model loaded in 200 to 290 ms instead of 2.5 to 2.8 s, a cached 50,400-document index in 0.8 to 1.4 s instead of 3.0 to 3.1 s, and the first client in a process in 1.9 to 2.2 s instead of 2.5 to 2.8 s. A client opened several idle minutes after the last one closed reconnects and opens the model again, which took 1.6 to 1.7 s. `close/1` no longer exchanges the project key a second time, and took about 0.8 s instead of 1.4 to 1.8 s.
- `load_index/3` and `load_indexes/3` need less memory. The index file, downloaded or read from `:cache_path`, is freed once it is parsed, and its vectors and documents move into the loaded index instead of being copied. A load that writes the download to `:cache_path` frees the file once it is written and copies the documents into the index. On an Apple M2, loading 250,000 documents with 384-dimension vectors peaked at 943 MB instead of 1,550 MB, and at about 1,210 MB when the load writes the download to `:cache_path`. Auto-refresh of an index loaded without `:cache_path` installs a newer version the same way. Search results and cache files are unchanged.
- Queries with a metadata filter test it while they score the vectors, in parallel on large indexes, and skip the vectors of documents it rejects. The filter values of `$gt`, `$gte`, `$lt`, `$lte` and `$near` are parsed once per query instead of once per document. On an Apple M2, an embedding or hybrid query over 100,000 documents with 1,536-dimension vectors and a filter that keeps 5% of them ran about six times faster. Results are unchanged.
- Creating an index whose name is taken fails with the code `:invalid_argument` and the message "An index with this name already exists. Delete it or choose another name.", and a call the service refuses because a build for the index is still running, such as adding documents during a build, fails the same way with "A build is already running for this index. Wait for it to finish, then try again.", instead of the generic "The Moss service rejected the request as invalid.". The code is unchanged, and `detail` still names the service's code.

### Deprecated

- Versions of `moss` below 1.2.0 reach end of support on 2026-12-17 and will stop working then. Upgrade to this release or a later one.

### Fixed

- `inspect/2` of a `Moss.Client` leaves out `project_key`, so crash reports, `IO.inspect/2` and error trackers no longer print the project key.
- `Moss.Client.new/3` and `Moss.Client.session/3` return `{:error, %Moss.Error{code: :invalid_argument}}` when the project id, project key, index name or model id is not a UTF-8 string. `new/3` used to raise an `ArgumentError` and `session/3` to return `{:error, {:badarg, stacktrace}}`, both with the project key in the stacktrace.
- `Moss.Client.create_index/4`, `create_index_from_files/5`, `add_docs/4` and `delete_docs/3` calls on one index run one at a time across every `Moss.Client` that uses the same loaded copy of the core. Each call keeps the index until it returns, the wait for its build included, so parallel writes to one index take as long as the same writes one after another. `Moss.Session.push_index/1` waits its turn with them, but keeps the index only until the service accepts the push, not through its build. Calls on different indexes still run in parallel. `delete_index/2` does not wait for them, since the service cancels a running build of the index it deletes. Calls on one index through separate clients used to reach the service together, which refused some of them and reported others as done without storing them: of three parallel `add_docs/4` calls with one new document each, only one document was stored. A call the service refuses because a build of the index is running, such as one started from another process, is sent again, with waits that grow from about one second to eight and add up to at most 60 seconds. If the service still refuses it after those waits, it fails with the code `:invalid_argument` and the message "A build is already running for this index. Wait for it to finish, then try again.", as it used to on the first refusal. Writes to one index from separate copies of the core, processes or hosts do not wait for each other. Such a write is sent again, with the same waits, only when the service refuses it with `BUILD_IN_PROGRESS`. The Moss cloud service refuses a write that overlaps a running build, but an index service without that refusal can accept the write and drop it.
- The `:indexes` documentation of `Moss.Inference.Responses.create/3` and the README say that Moss searches only the indexes a call names, so a call that leaves `:indexes` out runs no search, as the gateway does.
- The README links the Moss portal for credentials and passes them to `Moss.Client.new` as arguments, since it reads no environment variable for them.

## [1.13.0] - 2026-11-10

### Changed

- `Moss.Inference.Tasks.create/3` and `run/3` take `:api_key`, and send only that call's key as `X-Moss-Provider-Key`, for the task's model calls. They never send the client's `:api_key`, which is for `Responses`, so without a key in the call no provider key is sent; an empty one is an `invalid_request_error` before any request. The other task calls never send it, and take no `:api_key`.

## [1.12.0] - 2026-11-07

### Added

- `Moss.Inference.Tasks` runs browser tasks: an agent works toward a goal in a browser on Moss, within time and dollar limits. `run/3` queues a task and returns it once it ends, and `create/3`, `retrieve/3`, `cancel/3`, `wait/3`, `trace/3` and `Moss.Inference.Tasks.Files.list/3` and `content/4` do each step. Each returns `{:ok, value}` or `{:error, %Moss.Inference.Error{}}`, and uses the client's credentials, `MOSS_INFERENCE_URL`, timeouts and retries, but never its `:api_key`, and no task call goes again after a 409, which the files of an unfinished task return.
- `create/3` sends only the fields you give. Each create sends an `Idempotency-Key`, a new one per call or its `:idempotency_key` option, and the same one on every retry. The gateway answers a repeated key with the same body, within 24 hours, with the task it created, so a retried create never starts a second task. To retry a create yourself, pass your own key.
- `wait/3` and `run/3` poll every `:poll_interval`, `2_000` ms by default, until the task is neither `queued` nor `running`, and return a `failed` or `cancelled` task as `{:ok, task}`. Their `:timeout` limits the wait, each poll included, and past it they return a `"timeout"` error while the task goes on. Once the task is queued, every error they return has its id in the `task_id` field of `Moss.Inference.Error`.
- A task is a `Moss.Inference.Task` struct with `result`, `verification`, `usage` and `error` structs. `files_expire_at` is when the gateway removes the trace and files, 7 days after the task ends, after which they return a 410 `files_expired` error. `raw` holds the task as the gateway sent it, and `usage.raw` every usage field, such as `"browser_minutes"`. `Moss.Inference.Tasks.Files.content/4` returns a file's bytes and `content_type`, and never writes or opens the file.

## [1.11.0] - 2026-11-02

### Changed

- **Breaking change:** `Moss.Inference.Responses.create(client, params, opts)` replaces `Moss.Inference.Chat.Completions.create/3`, in the shape of OpenAI's Responses API, and calls `/responses` under the base URL. `params` take `input`, a string or a list of items, and `instructions` in place of `messages`, plus `max_output_tokens`. Function tools are flat, and so is a `tool_choice` that names one. Without `stream: true` it returns `{:ok, response}`, the `"response"` map of the last event, whose `"output"` holds the `"message"`, `"function_call"` and `"mcp_call"` items as the model sent them, plus `"output_text"`, the text of its messages joined, and `"request_id"`. With it, it returns `{:ok, %Moss.Inference.ResponseStream{}}`, an `Enumerable` of event maps, such as `response.output_text.delta`, that ends after `response.completed` or `response.incomplete`, and `Moss.Inference.ResponseStream.close/1` ends one early. A tool call's result goes back as a `function_call_output` item, after the output items. Usage has `input_tokens` and `output_tokens`. A `response.failed` or `error` event raises `Moss.Inference.Error`, and once an `mcp_call` item has arrived every error has the code `"failed_after_tool_call"`. A stream that ends, or sends `[DONE]`, before its last event is an `incomplete_stream`.
- Requires the `moss_core` 0.28.0 NIF.
- Every request the native core makes, such as model and index downloads, control-plane calls, authentication, uploads and telemetry, sends a `moss-sdk/<version>` User-Agent.

### Removed

- `Moss.Inference.Chat.Completions`, `Moss.Inference.ChatCompletionStream`, the joined `chat.completion` map with its choices, tool call joining and logprobs, and the `"moss_tool_step"` chunks and `"moss_tool_steps"` list.

### Fixed

- On Linux, TLS no longer trusts emSign ECC Root CA - G3, which `webpki-roots` 1.0.10 drops after the private keys of eight eMudhra intermediate CAs were compromised. macOS and Windows use the system trust store.

## [1.10.0] - 2026-10-23

### Added

- `Moss.Inference.McpServer` is an MCP server for `tools`: Moss calls its tools during the turn. It encodes to `{"type": "mcp", ...}` without its `nil` fields, and `inspect/2` leaves out `server_url` and `headers`.
- A chunk with `"moss_tool_step"` reports an MCP call before and after it runs, and a reply without `stream` lists them in `"moss_tool_steps"`. Any failure after a step has code `"failed_after_tool_call"`, since a tool may have changed data.
- `tools`, `tool_choice` and `parallel_tool_calls` are documented in `t:Moss.Inference.Chat.Completions.params/0`.
- `:max_retries` on `Moss.Inference.new/3` and on each call, default `2`, `0` for none. A call whose connection fails before the reply's headers, or that gets a 408, 409, 429 or 5xx reply, is sent again after the reply's `Retry-After` seconds when they are 60 or fewer, else after 0.5 s doubled each time up to 8 s, less up to 25%. The waits count against `:timeout`, a wait that would pass it is not taken, and a reply's `x-should-retry` header of `false` forbids a retry and `true` forces one. A stream that started is never sent again. After the last attempt the last error returns unchanged.
- `cache: false` on a call sends `X-Moss-Cache: off`, so Moss always asks the model instead of its reply cache.
- `stream.request_id` and a joined reply's `"request_id"` are the reply's `X-Moss-Request-Id` header, else `nil`.

### Changed

- `indexes: []` searches no index and sends `X-Moss-Retrieve: off`. Leaving `:indexes` out still searches every index.
- Each choice of a reply without `stream` has `"logprobs"`: `nil` when no chunk sent any, else `"content"` and `"refusal"`, each the chunks' lists joined in order, or `nil` when no chunk sent that key. Its `"usage"` keeps every field the gateway sent, such as `"completion_tokens_details"`.
- A tool call piece without an `"index"` joins the call of its choice that has its `"id"`, else the most recent call. A new id starts a new call instead when that call has an id already. Parallel calls sent without an index stay separate, even when their pieces interleave.
- The message of a reply without `stream` always has `"content"`: the text, else `nil` when it has tool calls and `""` when it has none, so it goes back in `messages` as it is.
- A reply without `stream` keeps every field of each tool call the model sent, such as Gemini's `extra_content`, joined the way Moss joins them, so a reply's message appended to `messages` sends them back unchanged. A call without an id or a name has `""` for it, not `nil`.
- `params` that give one key twice at any depth, such as `:content` and `"content"`, return an `invalid_request_error`, since JSON would send that key twice.
- On Linux with glibc, `unload_index/2`, `unload_indexes/2`, `close/1`, each refresh or reload that installs a newer version, and a session that swaps in a refreshed version or is freed hand the freed memory back to the operating system, so a long-running node shrinks when it unloads indexes. glibc used to keep those pages until something called `malloc_trim`.

## [1.9.0] - 2026-10-22

### Added

- `Moss.Inference` is a client for OpenAI's chat completions call, answered by Moss inference at `https://inference.moss.dev/v1`, which searches the indexes named in `:indexes` and adds what it finds to the prompt. The `MOSS_INFERENCE_URL` environment variable sets another base URL, read when a client is built. `Moss.Inference.new(project_id, project_key, opts)` returns a `%Moss.Inference{}` and raises `Moss.Inference.Error` for an empty credential or key, a project id with `:`, a credential or key that is not printable ASCII or starts or ends with a space or tab, a bad timeout, or a `MOSS_INFERENCE_URL` that is not an `http` or `https` URL with a host and no user info, query or fragment, in an error that names the variable and never its value. An unknown option raises `ArgumentError`, which names the option and never its value. It takes `:api_key`, optional, your own OpenAI, Anthropic or Google key, for a vendor model such as `gpt-4o-mini`: `moss` ignores it, and a vendor model without one is refused. It also takes `:timeout`, milliseconds for a whole call (default `:infinity`), and `:idle_timeout`, milliseconds Moss may stay silent before the reply headers or between two parts of the body (default `120_000`, `:infinity` disables it). `inspect/2` leaves out the keys.
- `Moss.Inference.Chat.Completions.create(client, params, opts)` sends the call. `params` is the OpenAI request body, with atom or string keys, and without `model` the call sends `"model" => "moss"`. `opts` takes `:indexes`, `:retrieve`, and `:api_key`, `:timeout` and `:idle_timeout` over the client's. `params` that hold one of these options, or `apiKey`, as an atom or string key, return an `invalid_request_error` that names the option and never its value. A provider key goes in a header, never in the body or an error, and an empty one, or one that starts or ends with a space or tab, is an error. A client that is not a `%Moss.Inference{}`, params that are not a map or an unknown option raises `ArgumentError`, which holds no key. With `stream: true` it returns `{:ok, %Moss.Inference.ChatCompletionStream{}}`, an `Enumerable` of chunk maps that raises `Moss.Inference.Error` if the reply fails after it starts. Without it, it returns `{:ok, completion}`, the whole reply as one `chat.completion` map with tool call arguments joined. A failure before the reply starts returns `{:error, %Moss.Inference.Error{}}` with `status`, `type` and `message`, `code`, the gateway's `error.code` as text, `request_id`, the reply's `X-Moss-Request-Id` header, and `retry_after`, an error reply's `Retry-After` header in milliseconds. A failure after the reply's headers carries the same `request_id`, and an error event its `code`. A redirect is an error with its status, never followed. An error reply that is not JSON has its body, on one line and cut to 300 characters, as the message. A reply that ends before `[DONE]`, or a connection reset mid-reply, is an `incomplete_stream`, an event or line over 1 MiB a `server_error`, and a silent reply a `timeout`. `Moss.Inference.ChatCompletionStream.close/1`, from any process, ends a stream without an error.
- Inference calls reuse idle connections, from any process, in a pool the `:moss` application starts. A reply read to its end gives its connection back, and a stream that stops early, fails or times out closes its own, as does a process that dies mid-stream. No call is sent twice: a pooled connection found closed is replaced before the call is written to it. A call never waits for the pool past its `:timeout`, and one that gets a pooled connection too late gives it back unused. The pool keeps up to 100 idle connections, each for at most 4 seconds. Without the `:moss` application running, each call opens its own connection.

### Changed

- The SDK depends on `jason` directly, and on `mint` 1.11 or later, the HTTP client the inference client uses. Earlier `mint` releases, and the `hpax` releases they allow, have published security advisories.
- Requires the `moss_core` 0.26.0 NIF. A `429` with the code `USAGE_LIMIT_EXCEEDED`, which Moss sends while a project is paused, fails on the first response with the code `:unauthorized` and the message "The project's usage limit has been reached; billing must be updated before it can be used.", instead of retrying for about 90 seconds and failing with `:network`. A cold start with a committed snapshot on disk fails the same way rather than serving the snapshot. Any other `429` still retries.

## [1.8.0] - 2026-10-20

### Added

- The `moss_core` package declares its license, PolyForm Shield 1.0.0, as `LicenseRef-PolyForm-Shield-1.0.0`, and it and each NIF archive carry the `LICENSE.txt` it names.
- Each `moss_core` NIF archive carries `LICENSE-THIRD-PARTY.txt`, the license and copyright notices of the third-party code the NIF links: the Rust crates of that target, ONNX Runtime and the components it includes, and the Rust standard library.
- `Moss.Session.save_to_disk/2` and `Moss.Session.load_from_disk/3` take the cache path as optional, and `load_from_disk(session, rebuild_legacy: false)` also works. Without one, or with an empty one, snapshots go in `sessions/<project id>/` under the client's `:cache_path`, else under the `MOSS_SESSION_CACHE_PATH` environment variable, which only session snapshots read, else under `moss` in the default cache directory: `~/.cache/moss` on macOS and Linux, `%LOCALAPPDATA%\moss` on Windows. A path you pass is used as before. `Moss.Client` keeps its `:cache_path`, and `MossCore.Nif.session_save_to_disk/3` and `session_load_from_disk/4` take the client's cache path.

### Changed

- Bumped `moss_core` dependency to 0.25.0.
- `Moss.Session.add_docs/3` on a session with a built-in model embeds the documents in batches of at most 512 padded tokens instead of 8,192, and tokenizes each batch on the thread that embeds it. Each model session runs 2 inference threads on a desktop or server host (macOS, Linux or Windows) with 8 or more cores, and 1 on a smaller host and for `moss-litelm`. Idle threads sleep instead of spinning. Embedding many documents needs less memory, and on a host that runs 2 threads it takes less time. Text queries on other sessions with the same model stay fast while it runs. `MOSS_EMBEDDING_INTRA_OP_THREADS` still sets the thread count on every platform.
- `moss-litelm` embeds each document in its own batch, so a document's vector equals the vector of its text embedded alone. Embedded in a batch, its vectors used to differ from that, with a cosine similarity as low as 0.989.

## [1.7.0] - 2026-10-14

### Added

- `Moss.Client.create_index_from_files/5` takes `:chunk_size` (200 to 2000 characters, default 1200) and `:chunk_overlap` (0 to half of `:chunk_size`, default 200 capped at half of `:chunk_size`) in `parse_options` to control how the parse pipeline splits extracted text. Out-of-range values return `{:error, %Moss.Error{code: :invalid_argument}}` before any upload.

### Changed

- Bumped `moss_core` dependency to 0.24.0.

## [1.6.0] - 2026-10-12

### Added

- `Moss.Session.save_to_disk/2` and `Moss.Session.load_from_disk/3` save a session to disk and restore it. `save_to_disk/2` writes the session under `<cache_path>/<name>/` and returns `:ok`; a failed or interrupted save leaves the last saved snapshot loadable. `load_from_disk/3` restores it into a session with the same name and returns `{:ok, doc_count}`. A missing or damaged snapshot returns `{:error, %Moss.Error{code: :deserialization}}` and leaves the session as it was. A snapshot that an older core saved for a built-in model has no model artifact identity: by default `load_from_disk/3` rebuilds it for a session opened with the same model, re-embedding the stored documents and saving the snapshot back in the same call, which needs the cloud for the model. When the model cannot be loaded it returns `{:error, %Moss.Error{code: :model_unavailable}}` and changes nothing. `rebuild_legacy: false` loads such a snapshot as a custom-model session. After a load, `add_docs/3` and `query/3` use the model the session took from the snapshot, so a custom-model snapshot needs embeddings.
- `Moss.Client.session/3` takes `auto_load_on_init: false` to open the session without loading the cloud index of that name. The session starts empty with `:model_id`, so `Moss.Session.load_from_disk/3` restores a saved session with no index download. `Moss.Session.push_index/1` before any load replaces the cloud index with the session's documents.
- `Moss.Session.model_id/1` returns the embedding model the session uses, or `"custom"`. A load moves the session to the loaded model, and `add_docs/3` and `query/3` read it from the core on every call.

### Changed

- Bumped `moss_core` dependency to 0.23.0.
- `Moss.Session.add_docs/3` and `delete_docs/2` update the keyword index in place instead of rebuilding it, and loads build it in one pass. Scores are unchanged.
- `add_docs/3` checks every document of a call first, so a call with a vector of another length adds nothing.
- A session keeps one copy of each document, and adds and loads move documents into the index instead of copying them.
- `load_index/2` into a session that holds documents replaces them instead of keeping stale copies.
- The token cache keeps a token until 60 seconds before it expires or for 90% of its life, whichever is later, so short-lived tokens are cached too.
- A 401 drops only the token it rejected from the cache, and a refused telemetry request keeps the token.
- A project key session fetches one token for its requests and its telemetry.
- `load_index/2` keeps the session's loaded model when the index uses the same model, instead of loading it again.
- The precompiled `moss_core` NIFs link the custom-minimal ONNX Runtime that the C, JavaScript and Python SDKs ship, with only the operators the built-in models use, instead of the full runtime. The x86_64 Linux NIF is built on Ubuntu 22.04 and needs glibc 2.35 or newer instead of 2.38. No API change.

### Removed

- The `req` dependency, which the SDK does not use, and with it `finch`, `mint` and `hpax`. Their releases with published security advisories no longer reach an app through the SDK. An app that used `req`, or one of its dependencies, through the SDK must declare it in its own `mix.exs`.

### Fixed

- `Moss.Session.load_index/2` moves the session to the model of the index it loads, as `load_from_disk/3` does, so after a custom-model index, or a built-in model index without a model artifact identity, loads into a built-in model session, `add_docs/3` takes the documents' embeddings instead of failing and `query/3` without an embedding returns `{:error, %Moss.Error{code: :invalid_argument}}`. Without `:model_id`, `Moss.Client.session/3` resumes such an index, an empty one included, instead of returning an error while it warms the default model. An explicit `:model_id` the index does not use returns `{:error, %Moss.Error{code: :invalid_argument}}` with a message that names both models.

## [1.5.1] - 2026-10-06

### Changed

- Bumped `moss_core` dependency to 0.22.1.

### Fixed

- `Moss.Session.push_index/1` on a session with a built-in model (`moss-minilm`, `moss-mediumlm`, `moss-litelm`) sends that model's id, so the service re-embeds the text with it and the pushed index loads and answers text queries like one built with `Moss.Client.create_index/4`. It used to be stamped `custom`, so a pushed session could not be resumed with text queries. A custom-model session still pushes its own embeddings.

## [1.5.0] - 2026-10-05

### Added

- `Moss.Session.close/1`, `Moss.IndexManager.close/1` and `Moss.Client.close/1` send the final usage telemetry, waiting until it is delivered or 2 seconds pass, and stop the process. Closing a process that already stopped returns `:ok`.
- `Moss.LoadIndexesResult` has `failed_codes`, mapping each name that did not load to the same code atom `Moss.Error` carries. The reasons in `failed` are the fixed messages, with no URLs, file paths or index names.

### Changed

- Bumped `moss_core` dependency to 0.22.0.
- **Behavior change:** `Moss.Session` and `Moss.IndexManager` trap exits, so a supervisor shutdown or the abnormal exit of a linked process runs the same close before the process stops. A process that starts one with `start_link/1` closes it when it exits, even normally. `Moss.Client.new/3` and `Moss.Client.session/3` start unlinked and then link, so a normal exit of their caller leaves the manager and the session running as before.
- **Breaking:** every `{:error, reason}` from this SDK carries a `%Moss.Error{}` instead of a binary. `code` is an atom to match on: `:invalid_argument`, `:not_found`, `:unauthorized`, `:network`, `:deserialization`, `:model_unavailable` or `:internal`. `message` is fixed text per kind of failure (for example `"Index not found."`) with no URLs, file paths or index names, and `detail` holds the native error text in release and debug NIF builds alike: diagnostic text for logs and support, at most 512 bytes, and not a stable contract. That text names the operation or host in place of a request URL, and the file in place of an absolute path. A failed response contributes only its HTTP status and the error code its body names, such as `HTTP 403 Forbidden: AccessDenied` from the object store or `HTTP 409 Conflict: INDEX_EXISTS` from the Moss service, never the rest of the body. `Moss.Error` is an exception and implements `String.Chars`, so `raise reason`, `Exception.message(reason)`, `inspect(reason)` and `"#{reason}"` keep working; code that treats `reason` as a binary (`reason <> ...`, `reason =~ ...`, `when is_binary(reason)`) must read `reason.message` or match on `reason.code` instead. Option errors the NIF raises itself (`parse_options`, metadata filters, file maps) keep their descriptive text as the `message` with code `:invalid_argument`. A text query on an index that cannot embed text returns the core's message, `"This index cannot embed text queries. Pass a query embedding, or use alpha 0 for keyword-only search."`, instead of a reworded one. The NIF no longer uses Rust `Debug` formatting for error text.
- The `detail` for a damaged on-device vector file or session snapshot names a numbered fault, such as `fault 1028` for a vector count that differs from the snapshot metadata, and no longer describes the file layout or the snapshot files.
- Built-in model loads (`moss-minilm`, `moss-mediumlm`, `moss-litelm`) are faster, most of all on arm64. No API change.
- `Moss.Session.add_docs/3` on a session with a built-in model embeds the documents in batches of at most 8,192 padded tokens, grouped by length, instead of one batch padded to the longest document. Large calls need far less memory and time: on an Apple M2, 5,000 short captions in one call took about 20 s with a 0.6 GB peak instead of about 119 s and 9.1 GB. A query embedding for the same model waits for one batch instead of the whole call. Embeddings come back in input order, with the same values to about 1e-7.
- **Behavior change:** a malformed `$near` filter value is rejected with an error naming the expected `"lat,lng,maxDistanceMeters"` format instead of matching nothing.
- **Breaking change:** `$gt`, `$gte`, `$lt` and `$lte` compare two plain decimals (`"42"`, `"-3.5"`) as numbers and two other values as text, and never match a plain decimal against any other value. Zero padded numbers such as `"07"` and forms such as `"1e3"` or `"NaN"` are text, so `"07"` no longer matches `$gt: "5"` and `"naming"` never matches `$gt: "999999"`. A condition still never matches a document that lacks the field, `$ne` and `$nin` included.
- A load with a cache path that finds no usable snapshot while the Moss service is unreachable reports `:network` instead of `:deserialization`. An auth URL that answers 404 or 410 reports `:internal` instead of `:not_found`. A refused index name keeps the naming rule as its message, and a file with an unsupported content type reads `A file has an unsupported content type.` A text call on a session whose model cannot embed returns `:invalid_argument` with the message `"This session's model cannot embed text. Pass embeddings with the documents and the query."`

### Fixed

- Usage telemetry that fails to upload is retried on the next flush, every event under a stable `eventId`, for up to an hour and 20,000 events, instead of being dropped.
- `load_index/3` on a `moss-minilm` or `moss-mediumlm` index returns `{:ok, info}` instead of `{:error, reason}` when the cloud is unreachable and it serves a `:cache_path` snapshot. The core warms the model inside the load and tolerates a warm that fails offline, so the SDK makes no second warm call after the load. The embedding model cannot be opened until the Moss cloud is reachable, so text queries with `alpha` above 0 fail until then. Keyword-only queries (`alpha: 0.0`) and queries that pass an `:embedding` keep working, and a later refresh or query warms the model once the cloud returns.
- `refresh_index/2` downloads nothing and returns `was_updated: false` when the cloud snapshot is no newer than the loaded one and uses the same model. It used to download the whole index and return `was_updated: true` every time. On an index served stale from its cache, such a refresh still warms the embedding model.
- A query whose stored vectors have another length than the query returns `{:error, %Moss.Error{code: :internal}}` instead of ranking those documents with score 0.

## [1.4.0] - 2026-09-29

### Added

- With a `:cache_path` and a snapshot of the index already on disk, `load_index/3` makes one metadata request with a 5 second budget instead of retrying. When that request fails on a transport error, or the auth service answers 500, 503, 429 or 408, the load serves the snapshot and starts the refresh poller, even without `auto_refresh: true`. A 404, 401 or 403 still returns `{:error, reason}`. Only a snapshot saved by `moss_core` 0.21.0 or later under the same project and cloud origin is served. For an index on `moss-minilm` or `moss-mediumlm`, `load_index/3` also opens the embedding model, which needs the cloud, so the load can still return `{:error, reason}` while the cloud is unreachable, though the index stays loaded.

### Changed

- Bumped `moss_core` dependency to 0.21.0.
- **Behavior change:** `Moss.QueryResultDoc.score` is the relevance of the hit to the query, from 0 to 1, in `query/4`, `query_multi_index/4` and `Moss.Session.query/3` alike. Results stay in hybrid order, so a lower-ranked result can show a higher score. Scores depend on the embedding model. A keyword-only query (`alpha: 0.0`) scores every hit 0.0. Code that relied on the top result scoring about 1.0, or on `query_multi_index/4` scores at `alpha: 1.0` being raw similarity, needs updating. A relevance floor (`:min_score`) is not available in this SDK.
- **Behavior change:** a query `:embedding` whose length differs from the index dimension returns `{:error, reason}` at `alpha: 0.0` as it does above 0; it used to be ignored at 0. An empty `embedding: []` counts as wrong-size in `query/4` and `Moss.Session.query/3`, so it returns `{:error, reason}` at every `alpha`, while `query_multi_index/4` reads it as no embedding. An `:embedding` of all zeros returns `{:error, reason}` when `alpha` is above 0. A blank query (empty or only whitespace) with no `:embedding` returns no hits at every `alpha` without running the embedding model (a `"custom"` session still requires `:embedding`), and with an `:embedding` ranks by it when `alpha` is above 0.
- Queries no longer send one telemetry request each. `index.query`, `index.query_multi` and `session.query` events are buffered and sent with the usage flush every 3 seconds and when the client or session process stops, as JSON arrays of up to 500 events, one request per array. Each event keeps the fields it had, including its own `latencyMs`. Up to 10,000 events wait between flushes; events past that are dropped and the count is logged. Usage counts are unchanged.
- Broad keyword-only and hybrid queries on large indexes are faster.

### Fixed

- A vector holding NaN or infinity returns `{:error, reason}` instead of reordering results without an error. Adding documents with one fails the whole call, naming the document and the position, and stores nothing. A query `:embedding` holding one fails at every `alpha`, and loading an index that stores one fails.
- Malformed index data and tokenizer files return `{:error, reason}` instead of raising from the NIF. An index whose stored vectors differ in length fails to load. A `tokenizer.json` whose truncation stride is not less than 512 minus its special tokens fails the model load. Deleting from an index stored without vectors works, and adding documents to it returns `{:error, reason}`.
- `load_index/3` and `load_indexes/3` with `auto_refresh: true` and `polling_interval: 0` poll at the default interval of 600 seconds. Before, the refresh task panicked as it started, so the index never refreshed while the load reported success. An interval above one year polls once a year.
- `Moss.Client` calls that name a cloud index (`create_index`, `create_index_from_files`, `get_index`, `delete_index`, `add_docs`, `delete_docs`, `get_docs`, `load_index`), `Moss.Session.load_index/2` and `Moss.Session.push_index/1` return an error for a name that is blank, `"."` or `".."`, contains `/` or a control character, or is longer than 256 bytes, before any request is sent, with a message that includes `Validation error: index name must not be blank, "." or "..", must not contain "/" or control characters, and must be at most 256 bytes`. `load_indexes` lists such a name in `failed`. Any other name is percent-encoded, and `get_docs` percent-encodes each document id, so an id containing `,`, `&` or a space returns that one document. Pass the raw name: a name that is already percent-encoded is encoded again and addresses a different index.
- `Moss.Client.add_docs/4` sends the `:upsert` option to the cloud when set. The service decides how to apply it.
- Keyword-only and hybrid queries order documents with equal keyword scores by their position in the index, so the same query returns the same results on every call. That order used to vary from call to call.
- When the auth service answers 500, 503, 429 or 408, the error includes `Authentication service temporarily unavailable (HTTP N)` and no response body. A 403 from the auth service returns `Authentication failed: invalid credentials`, as a 401 does.

## [1.3.0] - 2026-09-18

### Changed

- Bumped `moss_core` dependency to 0.20.0.
- Loading a built-in model (`moss-minilm`, `moss-mediumlm`, `moss-litelm`) now requires the Moss cloud to be reachable and fails with an error otherwise. No API change.

## [1.2.0] - 2026-09-08

### Added

- `Moss.Client.query_multi_index/4`: search several loaded indexes in one call and get the global top-k, each result tagged with its source `index_name` on `Moss.QueryResultDoc`. `:alpha` works as in `query/4` (default 0.8): `1.0` embedding-only, `0.0` keyword-only, in between hybrid via Reciprocal Rank Fusion; keyword scoring runs each index's own BM25 and merges hits by score before fusion. `:top_k` (default 10) caps the merged result. Local-only: every name must be loaded and share one embedding model.
- `Moss.Client.load_indexes/3`: best-effort bulk load returning `%Moss.LoadIndexesResult{loaded, failed}`; `Moss.Client.unload_indexes/2` to release loaded indexes idempotently.
- Requires a `moss_core` NIF release with `manager_load_indexes`, `manager_unload_indexes`, `manager_query_multi_index`, and `manager_query_multi_index_text`.

### Changed

- The per-device id is now sourced by the native core; `Moss.DeviceId` is removed. Same file (`~/.moss/.moss-device-id`), same id. `Moss.Client.new/3`'s `:cache_path` is forwarded to the core's `load_index`, which adopts `<cache_path>/.moss-device-id` (created when missing, as before) and also caches loaded indexes on disk under that directory; a blank `:cache_path` is treated as unset, and the `$XDG_CACHE_HOME/moss` location is no longer consulted. `Moss.Client.session/3` copies the client manager's resolved identity onto the session. `MossCore.Nif.manager_set_device_id/2` and `session_set_device_id/2` keep the current id when given `nil`; `manager_device_identity/1` and `session_set_identity/4` are new.
- Foundation models (`moss-minilm`, `moss-mediumlm`, `moss-litelm`) download in the native model format when the project has access to it, and resume interrupted downloads. No API change.

## [1.1.0] - 2026-08-26

### Added

- `Client.create_index_from_files/5` accepts a `parse_options` map controlling server-side extraction: `:use_high_resolution`, `:segmentation_method` ("smart_layout_detection" or "page_by_page"), `:ocr_mode` ("auto_ocr" or "full_ocr"), and `:merge_tables`. Atom or string keys are accepted; unknown keys and wrong value types raise a clear error.

### Changed

- Supported parse content types are `application/pdf` and the DOCX MIME, matching the parse service's admission check. Docs now state that `:name`, `:content_type`, and `:path` are all required per file.
- Job status `current_phase` includes the crawl and parse phases ("crawling", "parsing_documents", and the parser phases).
- Bumped `moss_core` dependency to 0.18.0.

### Fixed

- `Client.session/3` with invalid credentials returns `{:error, reason}` instead of exiting the calling process; sessions start unlinked and link on success.

### Included from earlier unreleased work

- Device-id contract for usage tracking: `Moss.Client.new/3` resolves a stable per-device id once and applies it to both manager and session telemetry, so a device counts once toward Monthly Active Devices across the whole client.

---

## [1.0.2] - 2026-08-06 (not published to Hex)

### Changed

- Repository-only version bump during the CLI/Elixir layout restructure; no package release was made. Hex releases jump from 1.0.1 directly to 1.1.0.

---

## [1.0.1] - 2026-04-05

### Changed

- Bumped `moss_core` dependency to 0.9.0.
- Session authentication now uses short-lived JWT tokens (enterprise plan required).
- Removed `validate_credentials` call from `Client.session/3`; credential exchange happens inside the Rust core during session init.
- Updated package metadata and README.

---

## [1.0.0] - 2026-04-01

### Changed

- Renamed package from `moss_session` to `moss`.
- Published as a public Hex package (no longer requires `organization: "moss"`).
- Bumped version to 1.0.0 stable.

---

## [1.0.0-beta.5] - 2026-03-16

### Changed

- Bumped `moss_core` dependency to 0.8.7, which fixes the precompiled NIF tarball for macOS — the file inside the archive is now named with the versioned filename so RustlerPrecompiled places it correctly in `priv/native`.

---

## [1.0.0-beta.4] - 2026-03-16

### Changed

- Bumped `moss_core` dependency to 0.8.6, which fixes precompiled NIF packaging for macOS — the binary is now correctly distributed as `.so` (required by RustlerPrecompiled) instead of `.dylib`.

---

## [1.0.0-beta.3] - 2026-03-16

### Changed

- Bumped `moss_core` dependency to 0.8.5.

---

## [1.0.0-beta.1] - 2026-03-12

Initial release of the `moss_session` Elixir SDK (later renamed to `moss` in 1.0.0) with local-first session indexing.

### Added

- **`Moss.Client`** — single entry point for all operations
  - `new/3` — creates a client; starts an internal local index manager
  - `session/3` — auto-loads from cloud if the named index exists; starts empty otherwise; pre-warms built-in models (`"moss-minilm"` / `"moss-mediumlm"`) to eliminate cold-start delay on first query
  - Cloud CRUD: `create_index/4` (model_id optional, defaults to `"moss-minilm"`), `add_docs/4`, `delete_docs/3`, `get_job_status/2`, `get_index/2`, `list_indexes/1`, `delete_index/2`, `get_docs/3`
  - Local index ops: `load_index/3`, `unload_index/2`, `has_index/2`, `query/4`, `refresh_index/2`, `get_index_info/2`
  - Generates a per-client UUID (`client_id`) propagated to all sessions and managers for telemetry correlation
- **`Moss.Session`** GenServer — local in-session index backed by Rust core
  - `add_docs/3` — built-in models embed automatically; `model_id: "custom"` reads `.embedding` from each `DocumentInfo`; returns `{added, updated}`
  - `delete_docs/2` — remove documents by ID
  - `get_docs/2` — retrieve documents (optionally filtered by ID list)
  - `query/3` — semantic search; built-in models embed automatically; `model_id: "custom"` requires `embedding:` opt; accepts metadata filters
  - `load_index/2` — load an existing cloud index into the session
  - `push_index/1` — push local index to cloud (create or replace); flushes telemetry
- **`Moss.Models`** — Elixir structs: `DocumentInfo`, `SearchResult`, `QueryResultDoc`, `IndexInfo`, `PushIndexResult`, `RefreshResult`, `SerializedIndex`, `MutationResult`, `JobStatusResponse`, `CredentialsInfo`, `ModelRef`
- **Metadata filtering** — all query functions accept `:filter` map with full operator support
  - Field conditions: `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte`, `$in`, `$nin`, `$near`
  - Logical combinators: `$and`, `$or` (fully nestable)
- **Background telemetry** — aggregated telemetry handled by the Rust core
- **Built-in models** — `"moss-minilm"` (fast) and `"moss-mediumlm"` (higher quality); embedding computation runs entirely in the Rust core via ONNX Runtime
- **`model_id: "custom"`** — bring your own pre-computed embeddings; no local model required
