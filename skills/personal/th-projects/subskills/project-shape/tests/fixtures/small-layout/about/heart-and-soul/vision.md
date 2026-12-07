# Vision

A greeter that answers by name, so a new user sees the tool work in one command.

## What is this NOT?

It is not a templating engine and it never reads the network.

## Non-Negotiable Rules

1. A greeting never fails silently. Enforced by: `tests/test_greet.sh`
2. Output is plain text that a shell pipeline can consume.

## V1 Ships

- `greet <name>` and a default greeting when no name is given.

## V1 Defers

- Localized greetings, until a user asks for a second language.
