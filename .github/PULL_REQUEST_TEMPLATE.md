name: Add a tool to Git What?
description: Use this template when contributing a new free/open-source tool to the directory.
title: "Add: <tool name> to <category>"
labels: ["new-tool"]
body:
  - type: input
    id: name
    attributes:
      label: Tool name
      placeholder: e.g. ripgrep
    validations:
      required: true
  - type: input
    id: repo
    attributes:
      label: GitHub repository URL
      placeholder: https://github.com/owner/repo
    validations:
      required: true
  - type: dropdown
    id: category
    attributes:
      label: Category
      options:
        - Games
        - Coding / Dev Tools
        - Apps
        - AI / ML
        - Research & Reference
        - Creative
        - Privacy / Security
        - Learning / Books
        - Automation / Scripts
    validations:
      required: true
  - type: dropdown
    id: tier
    attributes:
      label: Tier
      options:
        - Free / Open-Source
        - Paid / Commercial
        - Unknown / Check License
    validations:
      required: true
  - type: textarea
    id: description
    attributes:
      label: Plain-English description
      description: What does it do? Imagine telling a friend.
      placeholder: A blazingly fast search tool that respects .gitignore files.
    validations:
      required: true
  - type: input
    id: stars
    attributes:
      label: Approx stars (optional)
      placeholder: e.g. 48000
  - type: checkboxes
    id: checks
    attributes:
      label: Checklist
      options:
        - label: This is a real, working GitHub repo
        - label: It is free/open-source OR clearly tagged Paid
        - label: I have not duplicated an existing entry
