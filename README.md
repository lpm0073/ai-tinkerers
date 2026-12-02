# AI Tinkerers Demo

[![Checks](https://github.com/lpm0073/ai-tinkerers/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/lpm0073/ai-tinkerers/actions/workflows/checks.yml)
[![Docs](https://img.shields.io/badge/Read%20the%20Docs-smarter.sh-blue?logo=readthedocs)](https://docs.smarter.sh/en/latest/smarter-framework/smarter-manifests/stackademy.html)
[![Website](https://img.shields.io/badge/official%20web%20site-smarter.sh-blue?logo=google-chrome)](https://smarter.sh)
[![Slack](https://img.shields.io/badge/Slack-The%20Smarter%20Project-4A154B?logo=slack&logoColor=white)](https://join.slack.com/t/thesmarterproject/shared_invite/zt-4f0t6v46q-e2c5Of4hS4fBr_XwfQARCw)

**An AI course advisor for a fictional online coding academy that no AI model has ever heard of (because it doesn't exist), built as a [Smarter](https://smarter.sh) component-based application**

This demo was built for a lightning talk at [AI Tinkerers](https://aitinkerers.org/) in Cambridge, MA.

Ask ChatGPT, Claude or Gemini _"Does the AI Tinkerers Online Coding Academy offer a course on AI, for under
$1,000?"_ and none of them can answer. They may well know AI Tinkerers, but the online Coding Academy is fictional, so no AI model has ever seen its course catalogue. Its catalogue lives where your organization's data lives too: **in a private database**, behind a password, behind a firewall with no open ports, where no AI model can see it. Your products, prices, inventory, policies
and customers aren't in any model's training, and they change every day.

The way to give an AI model that data is
[**tool calling**](https://docs.smarter.sh/en/latest/smarter-resources/llmtool/how-tools-work.html): the model
asks your application to look something up, and answers from what comes back. But **connecting a private
database to an LLM's tool calls is cumbersome.** Someone has to describe each query to the model in the
format that each AI provider expects, turn the values that the model chooses into a query that can't be abused,
connect to the database securely, with credentials that the model never sees, run the query, trim the results to
fit the model, pass them back, and repeat until the model has its answer, for every provider, every model, every
database. It's a software project in its own right, and most teams that want an AI assistant over their own data
never finish it.

**Smarter's plugin architecture does all of that for you, with no code.** You describe the database, the query,
the connection, and the values that the model may fill in, in a few short text files called manifests, and Smarter does the rest.
This repository is a complete, working example: the Academy's AI course advisor answers students' questions from
the Academy's own private database, and from its private web API. The manifests for the advisors, their tools,
their database and API connections, and their passwords are all here.

## Meet the AI Tinkerers Online Coding Academy

The AI Tinkerers Online Coding Academy is a fictional online coding academy, sponsored by AI Tinkerers. It offers
48 computer science courses, from **CS101 Introduction to Computer Science** to **CS408 Professional Practice**, on
everything from web development and databases to cloud architecture, machine learning and quantum computing. Each
course has a code, a short description, a fee between $450 and $1,000, and usually a prerequisite: you take CS301
Machine Learning after CS210 Artificial Intelligence, which you take after CS107 Algorithms.

Every day, would-be students ask the same kinds of questions:

- _"Do you offer any courses on AI?"_
- _"My budget is $1,000. What courses can I take?"_
- _"I want to study programming. Where should I start?"_

The Academy wants an assistant on its website that answers them any time of day.

### The problem: the answers are in a private database

An AI model, however capable, knows only what was in its training data: a snapshot of the public internet.
The Academy's catalogue was never in it. It lives in the Academy's own database, behind a password, like most of
the data that any organization runs on. So a model asked about the Academy's courses can do one of two things. It can
say that it doesn't know, which helps nobody. Or, worse, it can make something up: a plausible course, at a
plausible price, that doesn't exist. That's called a _hallucination_, and a student who enrolls on the strength of
one won't be pleased.

Better instructions can't fix this, because the knowledge simply isn't in the model. Pasting the whole catalogue
into the prompt doesn't work either: real catalogues are large, they change, and a prompt that's out of date is
just a slower way to be wrong. The model has to be able to **ask the database**.

### Tool calling: how a model asks the database

Modern AI models can do something better than guess: they can ask for help. This is called
[**tool calling**](https://docs.smarter.sh/en/latest/smarter-resources/llmtool/how-tools-work.html) (or function
calling). The application tells the model which tools it may use, and what each one does. When a question needs
one, the model doesn't answer. Instead, it asks the application to run the tool, and says with which values. The
application runs it, and hands the result back to the model, which answers from those facts.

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

### Why connecting a private database to tool calls is so hard

The diagram looks simple. Building it isn't. Every arrow in it is code that someone has to write, secure and
maintain:

- **Describing the tool to the model.** Each query must be described as a function, with typed parameters, in the
  format that the AI provider expects. OpenAI, Google, Meta and the others each expect something slightly
  different.
- **Turning the model's values into a safe query.** The model chooses the values, from whatever the user typed. Put
  them into SQL carelessly, and a user can rewrite your query (_SQL injection_) and read, or destroy, your data.
- **Reaching the database.** It's private, so it needs a network route, a driver, a pool of connections, timeouts,
  sometimes an SSH tunnel or a proxy.
- **Keeping the credentials secret.** The database password must be stored encrypted, and must never reach the
  model, the prompt, the chat or the logs.
- **Running the conversation.** Send the question and the tools, receive the tool call, run it, trim the rows so
  that they fit the model, send them back, and repeat until the model answers, for every provider and model you
  support.
- **Operating it.** Logging every call, caching repeated queries, controlling costs, and changing any of it without
  breaking the assistant that your users depend on.

It's a software project in its own right, and it's different for every database and every web API. That's why
most teams that want an AI assistant over their own data never get there.

### The solution: Smarter's plugins, with no code

This is the problem that Smarter's [**plugin architecture**](https://docs.smarter.sh/en/latest/smarter-resources/smarter-llmtool.html)
was built to solve, and it's about half of Smarter. You describe what you want, in manifests, and Smarter does every
step above:

| What you write, in a manifest                                                | What Smarter does with it                                                                                      |
| ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| A **Secret**: the database password                                          | Stores it encrypted. Nothing else ever spells it out, and the model never sees it.                             |
| A **SqlConnection**: the database's address, user, and the Secret's name     | Connects to the database securely, with a pool of connections and timeouts.                                    |
| A **SqlPlugin**: the SQL query, and its parameters described in plain words  | Describes the tool to the model, puts the model's values into the query safely, runs it, and returns the rows. |
| An **LLMClient**: the AI model, its instructions, and the plugins it may use | Runs the whole conversation with the AI provider, tool calls included, and serves the chat.                    |

The same goes for a private web API, with an **ApiConnection** and an **ApiPlugin**.

So the Academy's course advisor, **Alvin**, never guesses. He looks the answer up, in the Academy's own data.

The Academy's catalogue lives in two places, as data often does in real organizations: in its registrar's
**database**, and behind its course catalogue's **web API**. These are the two most common uses of tool calling, so
this project builds Alvin twice, once for each:

| Assistant        | Looks up courses in            | With a                                                   |
| ---------------- | ------------------------------ | -------------------------------------------------------- |
| `aitinkerers_sql` | the course database (MariaDB)  | SqlPlugin: a SQL query, with the model's values in it    |
| `aitinkerers_api` | the course catalogue's web API | ApiPlugin: a web API call, with the model's values in it |

Both answer the same questions, so you can compare the two approaches side by side and copy whichever fits your
own data. Neither needed a line of code.

## What is included

The repository contains eight manifests:

| Folder | Manifests | Purpose |
| --- | --- | --- |
| [`src/secrets/`](src/secrets/) | 2 | Demo database password and course catalogue API key |
| [`src/connections/`](src/connections/) | 2 | SQL and API connections |
| [`src/plugins/`](src/plugins/) | 2 | SQL and API tools |
| [`src/llm-clients/`](src/llm-clients/) | 2 | The AI Tinkerers SQL and API assistants |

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
