# Stackademy AI Tinkerers

This repository contains the Smarter manifests needed to create two Stackademy course advisors:

- `stackademy_sql` searches Stackademy's course database through a SQL plugin.
- `stackademy_api` searches the course catalogue API through an API plugin.

Both LLMClients are named **Stanley** and answer questions about fictional Stackademy University courses.

## What is included

The repository contains eight manifests:

| Folder | Manifests | Purpose |
| --- | --- | --- |
| [`secrets/`](secrets/) | 2 | Demo database password and course catalogue API key |
| [`connections/`](connections/) | 2 | SQL and API connections |
| [`plugins/`](plugins/) | 2 | SQL and API tools |
| [`llm-clients/`](llm-clients/) | 2 | The Stackademy SQL and API assistants |

```mermaid
flowchart LR
    subgraph secrets["Secrets"]
        DBSecret["stackademy_catalog_db_password"]
        APISecret["stackademy_catalog_api_key"]
    end
    subgraph connections["Connections"]
        DBConnection["stackademy_catalog_db"]
        APIConnection["stackademy_catalog_api"]
    end
    subgraph plugins["Plugins"]
        SQLPlugin["stackademy_sql"]
        APIPlugin["stackademy_api"]
    end
    subgraph assistants["LLMClients"]
        SQLClient["stackademy_sql"]
        APIClient["stackademy_api"]
    end

    DBSecret --> DBConnection --> SQLPlugin --> SQLClient
    APISecret --> APIConnection --> APIPlugin --> APIClient
```

## Resources

### Secrets

The [secrets directory](secrets/) contains public demonstration credentials only:

- [`stackademy-catalog-db-password.yaml`](secrets/stackademy-catalog-db-password.yaml) supplies the read-only course database password.
- [`stackademy-catalog-api-key.yaml`](secrets/stackademy-catalog-api-key.yaml) supplies the course catalogue API key.

The values in these files are public demo credentials. Never commit real credentials to a repository.

### Connections

The [connections directory](connections/) contains:

- [`stackademy-catalog-db.yaml`](connections/stackademy-catalog-db.yaml), a `SqlConnection` for the `stackademy` MariaDB database.
- [`stackademy-catalog-api.yaml.tpl`](connections/stackademy-catalog-api.yaml.tpl), an `ApiConnection` template for the course catalogue API.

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

The [plugins directory](plugins/) contains one tool for each assistant:

- [`stackademy-sql.yaml`](plugins/stackademy-sql.yaml) converts the model's course filters into a parameterized SQL query.
- [`stackademy-api.yaml`](plugins/stackademy-api.yaml) converts the model's course filters into course catalogue API request parameters.

Both plugins accept:

- `description`: an optional course specialization such as `AI`, `mobile`, `web`, `database`, `network`, or `neural networks`.
- `max_cost`: an optional maximum course cost.

### LLMClients

The [llm-clients directory](llm-clients/) contains:

- [`stackademy-sql.yaml`](llm-clients/stackademy-sql.yaml), whose `plugins` list references `stackademy_sql`.
- [`stackademy-api.yaml`](llm-clients/stackademy-api.yaml), whose `plugins` list references `stackademy_api`.

Each manifest defines the model provider, model, system instructions, welcome message, example prompts, and chat window styles.

## Applying the manifests

Apply the manifests in dependency order through the Smarter web console's **Apply Manifest** page:

1. [`secrets/`](secrets/)
2. [`connections/stackademy-catalog-db.yaml`](connections/stackademy-catalog-db.yaml)
3. [`connections/stackademy-catalog-api.yaml.tpl`](connections/stackademy-catalog-api.yaml.tpl), or your resolved `.yaml` copy
4. [`plugins/`](plugins/)
5. [`llm-clients/`](llm-clients/)

A dependent resource can only refer to a resource that has already been created. Applying an unchanged manifest again updates the resource declaratively.

After applying the LLMClient manifests, open each one in the Smarter web console and choose **Chat**. Ask, for example:

> My budget is $1,000. What courses can I take?

The SQL and API assistants use their respective plugins to answer from Stackademy's course data.

## Reading a manifest

Every manifest has the same top-level structure:

```yaml
apiVersion: smarter.sh/v1
kind: LLMClient
metadata:
  name: stackademy_sql
  description: Stackademy SQL course advisor
  version: 1.0.0
  tags:
    - stackademy
    - sql
spec:
  plugins:
    - stackademy_sql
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
