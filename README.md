# AI Tinkerers Demo

[![Checks](https://github.com/lpm0073/ai-tinkerers/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/lpm0073/ai-tinkerers/actions/workflows/checks.yml)
[![Docs](https://img.shields.io/badge/Read%20the%20Docs-smarter.sh-blue?logo=readthedocs)](https://docs.smarter.sh/en/latest/smarter-framework/smarter-manifests/stackademy.html)
[![Website](https://img.shields.io/badge/official%20web%20site-smarter.sh-blue?logo=google-chrome)](https://smarter.sh)
[![Slack](https://img.shields.io/badge/Slack-The%20Smarter%20Project-4A154B?logo=slack&logoColor=white)](https://join.slack.com/t/thesmarterproject/shared_invite/zt-4f0t6v46q-e2c5Of4hS4fBr_XwfQARCw)

Two complete [Smarter](https://smarter.sh) component-based applications demonstrating respectively, SQL database and REST API integrations to LLM tool calls using Smarter managed resources.

**This demo was built for a lightning talk at [AI Tinkerers](https://aitinkerers.org/) in Cambridge, MA.**

## Background

The AI Tinkerers Online Coding Academy is a fictional online coding academy ostensibly sponsored by AI Tinkerers. Its 48 computer science courses, from **CS101 Introduction to Computer Science** to **CS408 Professional Practice**, cost
$450 to $1,000 each, and most have a prerequisite. The catalogue lives in a private MariaDB database and is also made available behind a private REST API. Both applications are online course sales assistants that answer questions like _"My budget
is $1,000. What AI courses can I take?"_ from that data.

The applications in this repo demonstrate a couple of Smarter's [Plugin](https://docs.smarter.sh/en/latest/smarter-resources/smarter-llmtool.html) extensions for [LLM Tool calling](https://docs.smarter.sh/en/latest/smarter-resources/llmtool/how-tools-work.html). More example applications are available at [https://blog.smarter.sh](https://blog.smarter.sh/category/tutorials/)

Both application stacks consist of the following:

| What you write, in a manifest                                       | What Smarter does with it                                                                  |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| A **Secret**: the database password                                 | Stores it encrypted. Nothing else refers to it except by name, and the model never sees it. |
| A **SqlConnection**: host, database, user, and the Secret's name    | Manages the connections: pooling, timeouts, and an SSH tunnel or proxy if you need one.   |
| A **SqlPlugin**: a parameterized SQL query, and its parameters      | Generates the tool schema, binds the model's arguments, runs the query, returns the rows. |
| An **LLMClient**: provider, model, system prompt, and plugin names  | Runs the tool-call loop with the provider and serves the chat.                            |

An **ApiConnection** and an **ApiPlugin** do the same for a REST API.

One request, end to end, through the SQL assistant:

```mermaid
sequenceDiagram
    actor Student
    participant Alvin as Alvin<br/>(Smarter LLMClient)
    participant Model as AI model
    participant DB as the Academy's<br/>course database
    Student->>Alvin: My budget is $1,000. What AI courses can I take?
    Alvin->>Model: the question, and the course search tool
    Model->>Alvin: call the course search tool,<br/>with description = AI, max_cost = 1000
    Alvin->>DB: SELECT ... WHERE description LIKE '%AI%' AND cost <= 1000
    DB->>Alvin: CS210 Artificial Intelligence, $700, ...
    Alvin->>Model: the courses that the tool found
    Model->>Alvin: an answer, from those courses
    Alvin->>Student: You can take CS210 Artificial Intelligence, for $700...
```

## What is included

The demo builds the Academy's course advisor, **Alvin**, twice: `aitinkerers_sql` over the database and
`aitinkerers_api` over the API. Both answer the same questions, so you can compare the two approaches side by
side. All Smarter managed resources are defined and declared with [YAML manifests](src/) similar to what Kubernetes uses.

```mermaid
flowchart LR
    subgraph secrets["Secrets"]
        DBSecret["aitinkerers_catalog_db_password"]
        APISecret["aitinkerers_catalog_api_key"]
    end
    subgraph connections["Connections"]
        DBConnection["aitinkerers_catalog_db"]
        APIConnection["aitinkerers_catalog_api"]
    end
    subgraph plugins["Plugins"]
        SQLPlugin["aitinkerers_sql"]
        APIPlugin["aitinkerers_api"]
    end
    subgraph assistants["LLMClients"]
        SQLClient["aitinkerers_sql"]
        APIClient["aitinkerers_api"]
    end

    DBSecret --> DBConnection --> SQLPlugin --> SQLClient
    APISecret --> APIConnection --> APIPlugin --> APIClient
```

Once they're applied, the Smarter web console shows the same stack. This is the **Architecture** tab of
`aitinkerers_sql`: the LLMClient, its AI provider, the SqlPlugin, the SqlConnection, and the database password
Secret.

![The Architecture tab of aitinkerers_sql in the Smarter web console](docs/static/application-stack.png)

## Resources

### Secrets

The [secrets directory](src/secrets/) contains public demonstration credentials only:

- [`aitinkerers-catalog-db-password.yaml`](src/secrets/aitinkerers-catalog-db-password.yaml) supplies the read-only course database password.
- [`aitinkerers-catalog-api-key.yaml`](src/secrets/aitinkerers-catalog-api-key.yaml) supplies the course catalogue API key.

The values in these files are public demo credentials. Never commit real credentials to a repository.

### Connections

The [connections directory](src/connections/) contains:

- [`aitinkerers-catalog-db.yaml`](src/connections/aitinkerers-catalog-db.yaml), a `SqlConnection` for the course database. The database, `stackademy`, its read-only user and the course catalogue API's route, `/api/v1/demos/stackademy/course-catalogue/`, keep the names of Smarter's built-in Stackademy example, whose catalogue this demo borrows: every Smarter platform creates them when it's set up.
- [`aitinkerers-catalog-api.yaml.tpl`](src/connections/aitinkerers-catalog-api.yaml.tpl), an `ApiConnection` template for the course catalogue API.

The API connection's `baseUrl` comes from `smarter_settings`. Both placeholders are filled in from `smarter_settings` by [`smarter/lib/manifest/template.py`](https://github.com/smarter-sh/smarter/blob/main/smarter/smarter/lib/manifest/template.py):

```yaml
baseUrl: ${environment_platform_scheme}://${environment_platform_domain}
```

| Placeholder | Value | Example |
| --- | --- | --- |
| `environment_platform_scheme` | the scheme of `smarter_settings.environment_url`, or `https` if it has none | `https`, or `http` in local development |
| `environment_platform_domain` | `smarter_settings.environment_platform_domain` | `alpha.platform.example.com`, or `localhost:9357` in local development |

The **Apply Manifest** page does not fill in templates. To apply this one yourself, save a copy ending in `.yaml`, replace `baseUrl` with your platform's URL, e.g. `https://alpha.platform.example.com`, and apply that copy.

### Plugins

The [plugins directory](src/plugins/) contains one tool for each assistant:

- [`aitinkerers-sql.yaml`](src/plugins/aitinkerers-sql.yaml) converts the model's course filters into a parameterized SQL query.
- [`aitinkerers-api.yaml`](src/plugins/aitinkerers-api.yaml) converts the model's course filters into course catalogue API request parameters.

Both plugins accept:

- `description`: an optional course specialization such as `AI`, `mobile`, `web`, `database`, `network`, or `neural networks`.
- `max_cost`: an optional maximum course cost.

### LLMClients

The [llm-clients directory](src/llm-clients/) contains:

- [`aitinkerers-sql.yaml`](src/llm-clients/aitinkerers-sql.yaml), whose `plugins` list references `aitinkerers_sql`.
- [`aitinkerers-api.yaml`](src/llm-clients/aitinkerers-api.yaml), whose `plugins` list references `aitinkerers_api`.

Each manifest defines the model provider, model, system instructions, welcome message, example prompts, and chat window styles.

## Applying the manifests

Apply the manifests in dependency order through the Smarter web console's **Apply Manifest** page:

1. [`src/secrets/`](src/secrets/)
2. [`src/connections/aitinkerers-catalog-db.yaml`](src/connections/aitinkerers-catalog-db.yaml)
3. [`src/connections/aitinkerers-catalog-api.yaml.tpl`](src/connections/aitinkerers-catalog-api.yaml.tpl), or your resolved `.yaml` copy
4. [`src/plugins/`](src/plugins/)
5. [`src/llm-clients/`](src/llm-clients/)

A dependent resource can only refer to a resource that has already been created. Applying an unchanged manifest again updates the resource declaratively.

You can also apply them all at once: on the **Apply Manifest** page, choose **From a GitHub repository**, enter
`https://github.com/lpm0073/ai-tinkerers` and choose **Apply repository**. Smarter applies every manifest in
dependency order and lists the result of each.

![All eight manifests applied from this repository on the Apply Manifest page](docs/static/batch-apply.png)

After applying the LLMClient manifests, open each one in the Smarter web console and choose **Chat**. Ask, for example:

> My budget is $1,000. What courses can I take?

The SQL and API assistants use their respective plugins to answer from the Academy's course data.

## Reading a manifest

Every manifest has the same top-level structure:

```yaml
apiVersion: smarter.sh/v1
kind: LLMClient
metadata:
  name: aitinkerers_sql
  description: AI Tinkerers SQL course advisor
  version: 1.0.0
  tags:
    - aitinkerers
    - sql
spec:
  plugins:
    - aitinkerers_sql
```

- `apiVersion` is the Smarter manifest format version.
- `kind` identifies the resource type.
- `metadata.name` is the resource name used by other manifests.
- `metadata.description`, `metadata.version`, `metadata.tags`, and `metadata.annotations` describe and identify the resource.
- `spec` contains the settings for that kind of resource.

Smarter writes a `status` section for existing resources. It is runtime state and should not be committed as part of a source manifest.

## Making changes

To customize an assistant:

1. Fork or clone this repository.
2. Rename resource names consistently, including each `plugins` reference in the LLMClient manifests.
3. Change prompts, welcome text, example prompts, or styles.
4. Commit the change and apply the updated manifest to your Smarter platform.

The assistant manifests use:

- `deployed: false`, so they are available in the workbench but do not receive a public web address.
- `allowedOrigins` for domains permitted to embed the deployed chat.

Set `deployed: true` and apply an updated LLMClient manifest only when you are ready to publish one of the assistants.
