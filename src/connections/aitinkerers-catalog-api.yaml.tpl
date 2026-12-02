# The api of this platform, whose /api/v1/demos/stackademy/course-catalogue/ is the AI Tinkerers Online Coding Academy's course catalogue.
# The route keeps the name of Smarter's built-in Stackademy example, whose course catalogue this demo borrows.
#
# This file is a template. When a Smarter platform loads this repository, it fills in the two placeholders
# of baseUrl below with its own address, e.g. https://alpha.platform.example.com, or
# http://localhost:9357 in local development, so that the AI Tinkerers ApiPlugin queries the api of its own
# platform. To apply this file yourself, save a copy as a .yaml file with your platform's address in baseUrl.
#
# The course catalogue is password protected: this connection sends its apiKey Secret as a bearer
# token. The course catalogue accepts only the apiKey Secret of the Smarter account's own ApiConnection,
# stackademy_catalog_api, so aitinkerers_catalog_api_key holds the same public demo value.
apiVersion: smarter.sh/v1
kind: ApiConnection
metadata:
  description: Api connection to this platform's AI Tinkerers Online Coding Academy course catalogue, /api/v1/demos/stackademy/course-catalogue/
  name: aitinkerers_catalog_api
  version: 1.0.0
  tags:
    - aitinkerers
    - api
  annotations:
    smarter.sh/aitinkerers/owner: AI Tinkerers Online Coding Academy IT
    smarter.sh/aitinkerers/purpose: the course catalogue api, for the AI Tinkerers API advisor
spec:
  connection:
    baseUrl: ${environment_platform_scheme}://${environment_platform_domain}
    timeout: 30
    authMethod: token
    apiKey: aitinkerers_catalog_api_key
