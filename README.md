# LangChain MCP Client

This project is an interactive command-line client that connects a Google Gemini model to tools exposed by four Model Context Protocol (MCP) servers. The client reads the server launch commands from `config.json`, starts each server over standard input/output (stdio), discovers its tools, and gives those tools to a LangChain agent.

## MCP servers and tools

| Config name | Server | Tool | Inputs | Purpose |
| --- | --- | --- | --- | --- |
| `terminal_server` | Terminal server | `run_command` | `command` (string) | Runs a terminal command with the MCP server's configured workspace as its working directory and returns its output. |
| `addition_server` | Addition server | `do_addition` | `a` (integer), `b` (integer) | Adds two integers and returns their sum. |
| `check_weather` | Weather server | `check_weather` | `location` (string) | Fetches current conditions for a city or location from wttr.in. |
| `job_recommendation` | Job recommendation server | `fetchlinkedin` | `listofkey` (string) | Searches LinkedIn jobs using the supplied search keywords. |
| `job_recommendation` | Job recommendation server | `fetchnaukri` | `listofkey` (string) | Searches Naukri jobs using the supplied search keywords. |

The model chooses a tool based on the user's request. For example, try:

- `Add 17 and 25.`
- `What's the current weather in London?`
- `Run the command "dir" in the workspace.`
- `Find LinkedIn jobs for Python developer in Bangalore.`
- `Find Naukri jobs for data analyst in Pune.`

The weather service needs internet access. Its response is provided by wttr.in and may be unavailable if that service or the network is down.

The job recommendation tools require an internet connection and valid Apify credentials. They use Apify actors to retrieve LinkedIn and Naukri listings, so availability and the number of results depend on those services.

## Requirements

- Windows (the checked-in `config.json` currently uses Windows paths)
- Python 3.12 or later and [uv](https://docs.astral.sh/uv/)
- A Google Gemini API key
- Internet access for the Gemini API, package installation (if needed), live weather lookups, and job searches
- An Apify API token and the actor IDs for the LinkedIn and Naukri job sources

The client dependencies are declared in `pyproject.toml` and pinned by `uv.lock`. Each server is a separate Python script and is started by the configured `uv` command.

## Setup

1. Open a terminal in the `client/mcp-clients` directory.
2. Install/synchronize the client environment:

   ```powershell
   uv sync
   ```

3. Create a `.env` file in this directory and set your Gemini API key:

   ```dotenv
   GOOGLE_API_KEY=your_google_gemini_api_key
   ```

   Keep this key private. Do not commit `.env` or paste the key into `config.json`.

   The job recommendation server uses a separate `.env` file in `server/job_recommendation/.env`. Add its private credentials there:

   ```dotenv
   APIFY_API_TOKEN=your_apify_api_token
   LINKEDIN_ACTOR_ID=your_linkedin_apify_actor_id
   NAUKRI_ACTOR_ID=your_naukri_apify_actor_id
   ```

   Keep all credentials private. Do not commit real tokens or actor credentials.

4. Check `config.json`. Its `mcpServers` object must contain the four server entries shown above. Each entry supplies a `command` and `args` used to start that MCP server. The current file contains absolute paths to `uv.exe` and the server scripts; update those paths to match where you cloned or moved this repository. For example, update the `C:\\Users\\...` paths if your Windows username or checkout location differs.

   The config's launch command uses the equivalent of:

   ```text
   uv run --with mcp[cli] mcp run <path-to-server-main.py>
   ```

   The four script paths should point to:

   ```text
   server/terminal_server/main.py
   server/addition_server/main.py
   server/weather_mcp/main.py
   server/job_recommendation/mcp_server.py
   ```

   These paths are relative to the repository root when locating the files; in `config.json`, provide the actual absolute paths required by your machine.

5. Ensure the terminal server's configured workspace directory exists. In `server/terminal_server/main.py`, its default is `~/work/learn/AI/MCP_Server/workspace`; change that value if you want commands to start in a different directory.

## Run the client

From `client/mcp-clients`, start the interactive client with:

```powershell
uv run langchain_mcp_client_with_config.py
```

The client loads `config.json` from its own directory by default. To use another configuration file, set `CONFIG` to its path before starting the client:

```powershell
$env:CONFIG = "C:\path\to\config.json"
uv run langchain_mcp_client_with_config.py
```

When startup succeeds, the client reports the servers it connects to and the tools it loads, then displays a `Query:` prompt. Type a request in natural language to use the tools. Type `quit` to end the session; the client closes its MCP connections on exit.

## Configuration and request flow

The client uses the `CONFIG` environment variable when it is set. Otherwise, it falls back to `config.json` beside `langchain_mcp_client_with_config.py`. The JSON structure is:

```json
{
  "mcpServers": {
    "server_name": {
      "command": "path-to-uv",
      "args": [
        "run",
        "--with",
        "mcp[cli]",
        "mcp",
        "run",
        "path-to-server-main.py"
      ]
    }
  }
}
```

For each configured server, the client starts a process, initializes an MCP session over stdio, and loads the tools exposed by that server. It combines all successfully loaded tools and provides them to a Gemini-powered LangChain agent. The model can respond directly or request one of the tools; the client returns the tool result to the model and prints the final response.

The model is configured in `langchain_mcp_client_with_config.py` as `gemini-3.5-flash-lite`. The API key is read from `GOOGLE_API_KEY`, including from the `.env` file loaded by the script.

## Tool details and safety

### Terminal: `run_command(command)`

Runs a command using Python's shell execution with the configured workspace as its current working directory. It returns standard output, or standard error if there is no standard output.

**Important:** The workspace is only the command's starting directory, not a security sandbox. Shell commands run with the permissions of the user running the client and may access files outside that directory. Only use this tool with commands and requests you trust.

### Addition: `do_addition(a, b)`

Accepts two integers and returns `a + b`. For example, a request to add 17 and 25 should call the tool with `a=17` and `b=25`, returning `42`.

### Weather: `check_weather(location)`

Accepts a city or location name and retrieves a concise current-weather response from `https://wttr.in/<location>?format=3`. It requires an internet connection and returns the service response as text.

### Job recommendation: `fetchlinkedin(listofkey)`

Accepts a job search string in `listofkey` and uses the configured Apify LinkedIn actor to retrieve matching job listings. The server reads `APIFY_API_TOKEN` and `LINKEDIN_ACTOR_ID` from `server/job_recommendation/.env`.

### Job recommendation: `fetchnaukri(listofkey)`

Accepts a job search string in `listofkey` and uses the configured Apify Naukri actor to retrieve matching job listings. The server reads `APIFY_API_TOKEN` and `NAUKRI_ACTOR_ID` from `server/job_recommendation/.env`.

Both job tools currently pass the search keywords as a single string. They default to a location of `india` and return up to 60 listings for the underlying source, subject to actor behavior and available results.

## Troubleshooting

- **A server fails to start:** Confirm that its script path and the `uv.exe` path in `config.json` exist. On Windows, JSON path separators must be escaped as `\\`.
- **No MCP tools load:** Check the server entry's `command` and `args`, ensure `uv` is installed, and run the relevant server command from a terminal to see its startup error.
- **Gemini authentication fails:** Confirm `GOOGLE_API_KEY` is set in `.env` or the process environment and that the key is valid.
- **Gemini or tool-calling request fails:** Check internet access and the installed dependency versions (`uv sync` restores versions from `uv.lock`). Read the complete error output for API/model compatibility details.
- **Weather lookup fails:** Confirm internet access and try another city name; wttr.in is an external service.
- **Job search fails or is empty:** Confirm `server/job_recommendation/.env` contains a valid `APIFY_API_TOKEN`, `LINKEDIN_ACTOR_ID`, and `NAUKRI_ACTOR_ID`. Check internet access and the Apify actor status, and try broader or less location-specific keywords.
- **Terminal command fails:** Confirm the configured workspace exists and that the command is valid for the shell on your operating system.
