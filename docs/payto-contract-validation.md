# PayTo contract and client validation fixes

Reviewed against smoke #884 and the [Create PayTo Agreement reference](https://shabaaspay-pay.readme.io/reference/post_api-public-payment-agreement).

- The generated REST contract preserves the current HTTP 400 and 422 examples. Maintain the agreement requirements in restapi/operations.json and regenerate both exports with scripts/api_contract.py.
- The REST YAML and toolkit unconditionally required PayID, while the OpenAPI YAML described conditional BSB/account inputs. Both YAMLs now express the conditional identifier rule with OpenAPI 3.0-compatible `oneOf` rather than unsupported `if`/`then`.
- Tool and direct API client validate BSB/account or PayID inputs before any network request. Bank identifiers accept strings (preserving leading zeroes) and existing numeric inputs. The tool no longer forwards its authorization/presentation options inside the agreement payload.

Verification: `npm run test -w @shabaaspay/agent-toolkit` builds TypeScript and tests identifier validation, valid bank inputs, no-HTTP rejection and credential-field exclusion. Tests use stub clients; no real agreement or payment is created.

## Server verification

Historical tests #882–884 reported incomplete bank details being accepted. Verify current server rejection separately before release. These client tests do not certify server behaviour.
