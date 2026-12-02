# AI Tinkerers live demo

**Total time: about 5:15**

---

## 1. What Smarter is, and who it's for (1:20)

>[talking head] in late 2022 I set out to create an [instructional tool](https://github.com/FullStackWithLawrence/aws-openai) for working with LLM tool calls. That ended up being a dismal failure, not because it didn't work but because no student could understand it. Too many languages and too much in the way of technical know-how requirements across a variety of topics. So the project I'm about to show you was born out of that experience and its my 2nd attempt.

>[talking head] The Smarter Project is an open source Docker-based Python-Django project that began in 2023. It's web console based and focuses more broadly on how non-technical professionals can leverage generative AI for their jobs. Smarter runs natively on Kubernetes or on your laptop. It's been in production for a year, around a thousand students have used it so far, and it recently bumped to version 1.0.

>[voiceover] It's used two ways: organizations use it to build governed AI applications, and instructors like me use it to teach AI. Both groups need the same thing: an AI application that works with shareable, interchangeable managed resources that can interact with *their* private data and IT services. So that's what I'm going to build for you right now, in three minutes.
---

**Internal notes:** this room knows tool calling as well as you do. Explain nothing about the loop, function schemas or hallucination. Spend every second on what they haven't seen: the declarative resource model, GitOps apply by an ordinary user, credential indirection, and where the tool call actually runs.

---

## 2. Build an application from a GitHub repo (1:02)

- On screen: the console tab, **Apply Manifest → From a GitHub repository**, URL already filled in.

>Our demo is a chatbot course sales assistant for a fictitious AI Tinkerers Online Coding Academy, a made-up school whose course catalog sits in a private MariaDB database that no LLM training set has ever seen before. In Smarter the entire app is defined with around a half dozen YAML files managed in a public GitHub repo. They look a lot like Kubernetes manifests and for the adventurous types there's even a CLI that behaves exactly like kubectl. But I'm going to create everything right now using the web console instead.

- Click **Apply repository**. While the stepper moves Queued → Clone → Apply and the rows turn green:

>Smarter scans the repo contents, builds a dependency graph, and then applies each of these serially. It's an idempotent update, just like `kubectl apply`. Ok, we just created a collection of managed resources, but, it doesn't deploy anything. So lets head over the Prompt Engineer Workbench to see if they work.

- Point at the four kinds in the KIND column: two of each. **8 applied, 0 failed.**

## 3. Run the application from the workbench (0:25)

- **LLM Clients**: the two AI Tinkerers assistants. Open `aitinkerers_sql` in the Prompt Engineer Workbench and click *"My budget is $1,000. What courses can I take?"*

>This is basically an IDE for prompt engineers. This is where my students spend most of their time. They can drill down all the way into the belly of the beast if they want, which is pretty amazing.

## 4. The stack, the tool, and the credential (1:33)

- Open the **Architecture** tab of `aitinkerers_sql`: LLMClient → shared Provider → SqlPlugin → SqlConnection → Secret.

>This is the application stack that we just built. Each component is independently owned, versioned and swappable, and the platform is LLM provider agnostic: change `provider` and `defaultModel` and the same tool runs against a completely different vendor's model.

- Architecture tab, `SQLPLUGIN`.

>This is the tool declaration: a parameterized query and two typed parameters. The Smarter runtime maps the tool parameters into valid LLM tool parameters. The platform processes tools like this in a queued asynchronous sandbox that works like Codejail.

- Architecture tab, `SQLCONNECTION`.

>The connection provides attributes for a variety of common SQL connection schemes. We're inside the VPC on the private network, so we're keeping this simple. For the avoidance of doubt, the password you see is just the name of a Smarter Secret: the real value is stored encrypted and works much like Django's user password field.

- Architecture tab, `PROVIDER`

>Similarly the OpenAI provider and its api key `openai`, both shared resources, are available to the application at runtime.

- Open `aitinkerers_api` in the Workbench and ask the same question.

>Same question, same answer, but this one came via a password-protected REST API instead of the database.

>LLM Clients are deployable resources btw, and there's a wizard style gui to help you with next steps for whatever it is you have in mind.

## 5. The close (0:56)

>Smarter is completely open source: not freemium, no paid tier. You can install it on your laptop in about 20 minutes, with an "almost" one-click `make` command.

>It ships with more than a hundred prebuilt components and more than three dozen applications that cover most real-world use cases, so you rarely start from a blank page. And for instructors, the documentation includes a complete library of course templates.

>There's a lot that you didn't see due to time constraints: self-hosted LLM models, vectorstores, orchestrators, guardrails and security to name a few. Mind you, we take security seriously and we've done a lot to harden the platform up to enterprise standards. We've also done a lot in terms of making cost-efficient use of billable cloud infrastructure resources.

>It's all at smarter.sh, and today's demo is at github.com/lpm0073/ai-tinkerers. Thanks.
