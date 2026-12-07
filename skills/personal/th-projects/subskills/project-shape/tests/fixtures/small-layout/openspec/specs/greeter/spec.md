# Greeter

## Purpose

Greets a user by name from the command line.

## Requirements

### Requirement: Named greeting
The greeter SHALL print `Hello, <name>` when given a name.

ID: REQ-greeter-001
Source: about/heart-and-soul/vision.md rule 2
Scope: v1-mandatory

#### Scenario: Name given
- **WHEN** the user runs `greet Ada`
- **THEN** the output is `Hello, Ada`

### Requirement: Default greeting
The greeter SHALL print `Hello, world` when no name is given.

ID: REQ-greeter-002
Source: about/heart-and-soul/vision.md rule 2
Scope: v1-mandatory

#### Scenario: No name
- **WHEN** the user runs `greet`
- **THEN** the output is `Hello, world`

### Requirement: Unknown flag fails loudly
The greeter MUST exit non-zero and name the flag when given an unknown flag.

ID: REQ-greeter-003
Source: about/heart-and-soul/vision.md rule 1
Scope: v1-mandatory

#### Scenario: Unknown flag
- **WHEN** the user runs `greet --shout`
- **THEN** the exit status is non-zero and stderr names `--shout`
