# Project Architecture

> **A Digital Project Secretary, not another Project Management Tool.**

This document explains the architectural vision, guiding principles, and core design decisions behind the project. Rather than focusing on implementation details, it explains _why_ the system is built the way it is.

---

# Vision

Most project management software focuses on tracking work.

This project focuses on **understanding and organizing project knowledge**.

The application acts as a **Digital Project Secretary**.

The user manages the project.

The secretary manages the project's knowledge.

Its responsibilities are to:

- Capture information
- Organize information
- Remember information
- Monitor project health
- Retrieve information
- Coordinate related work

The goal is to ensure project information is never lost, forgotten, or disconnected.

---

# Core Philosophy

The architecture is built around a few fundamental principles.

## Projects are Knowledge

A project is more than a collection of tasks.

It contains:

- Requirements
- Decisions
- Risks
- Meeting notes
- Documentation
- References
- Relationships
- Context

All of these pieces form a connected knowledge base.

---

## AI is an Assistant, not the System

Many modern tools attempt to solve everything using AI.

This project intentionally avoids that.

AI is expensive, non-deterministic, and should only be used where reasoning is genuinely required.

Examples include:

- Extracting structured information
- Understanding natural language
- Answering questions
- Writing summaries
- Making suggestions

Everything else should be handled using deterministic software.

---

## Metadata is the Source of Truth

Every entity consists of two parts:

### Content

Human-readable documentation stored as Markdown.

### Metadata

Structured information stored inside PostgreSQL.

Examples include:

- Status
- Owner
- Due dates
- Contexts
- Relationships
- Activity
- Health
- Completion

Metadata powers the application.

Markdown explains the work.

---

## Relationships are First-Class Data

Project information should never exist in isolation.

Entities are connected using typed relationships.

Examples:

- implements
- depends_on
- blocks
- affects
- mentions
- references
- related_to

Together these relationships create a project knowledge graph that allows the application to understand how information is connected.

---

## One Concept: Context

Instead of introducing many overlapping organizational systems such as:

- Sprint
- Phase
- Module
- Version
- Client

The application uses a single abstraction:

**Context**

Examples:

- Planning
- Development
- Testing
- Authentication
- Payments
- v2.0
- Client ABC

Entities may belong to multiple contexts simultaneously.

Contexts become the primary way users focus on specific parts of a project.

---

# Core Project Model

Every project consists of structured entities.

Current entity types include:

- Task
- Requirement
- Note
- Meeting Note
- Decision
- Risk
- Reference

Every entity shares a common architecture while allowing different behavior depending on its type.

---

# Knowledge Graph

All entities are connected together.

```

Requirement
│
implements
│
Task
│
mentioned_in
│
Meeting Note
│
affects
│
Decision

```

Rather than storing isolated documents, the application continuously builds a graph of project knowledge.

This enables powerful retrieval and reasoning without requiring AI to understand the entire project every time.

---

# Metadata

Every entity contains structured metadata.

## Core Metadata

- ID
- Title
- Entity Type
- Project
- Created By
- Created At
- Updated At
- Status
- Archived

## Organization

- Contexts

## Timeline

- Start Date
- Due Date
- Reminder
- Completed At

## Ownership

- Owner
- Reviewer
- Watchers

## Relationships

Stored independently from the entity.

## Derived Metadata

Automatically calculated.

Examples:

- Days Remaining
- Overdue
- Health Score
- Completion
- Dependency Count
- Activity Score
- Last Mentioned
- Stale

Users never edit derived metadata manually.

---

# Project Monitoring

Monitoring should not require AI.

Instead, the application continuously evaluates metadata using deterministic rules.

Examples:

- overdue work
- stale documentation
- blocked tasks
- dependency issues
- missing documentation
- deadline risks
- project health

This makes the application predictable, inexpensive, and explainable.

---

# Secretary Responsibilities

The Digital Secretary has six core responsibilities.

## Capture

Convert user input into structured project knowledge.

---

## Organize

Maintain metadata, contexts, and relationships automatically.

---

## Remember

Serve as the long-term memory of the project.

Nothing important should be forgotten.

---

## Monitor

Evaluate project health continuously using deterministic rules.

---

## Retrieve

Answer user questions using metadata, relationships, graph traversal, semantic search, and AI when reasoning is required.

---

## Coordinate

Detect when changes affect other work and recommend appropriate actions.

The secretary suggests changes but does not modify project data without user approval.

---

# Content Storage

Documentation is stored as **normalized Markdown**.

Supported features include:

- Headings
- Paragraphs
- Bullet lists
- Numbered lists
- Checklists
- Tables
- Quotes
- Code blocks
- Links
- Bold
- Italics

Markdown was selected because it is:

- Human readable
- AI friendly
- Easy to version
- Easy to diff
- Simple to edit
- Widely supported

Metadata is never embedded inside Markdown.

---

# System Architecture

```

                User
                  │
                  ▼
            React Frontend
                  │
                  ▼
             FastAPI Backend
                  │
      ┌───────────┼────────────┐
      ▼           ▼            ▼
 Metadata     Relationships   AI
   Engine         Engine     Services
      │           │
      └──────┬────┘
             ▼
      Knowledge Graph
             │
             ▼
        Rule Engine
             │
             ▼
       Health Engine
             │
             ▼
        PostgreSQL

```

FastAPI acts as the single source of truth.

Business logic never lives exclusively in the frontend.

---

# AI Architecture

AI is invoked only when reasoning is required.

Examples:

- Capture structured information from text
- Summarize meetings
- Answer natural language questions
- Generate suggestions

AI is **not** responsible for:

- Monitoring projects
- Calculating health
- Managing metadata
- Tracking deadlines
- Maintaining relationships

Those responsibilities belong to deterministic services.

---

# Background Processing

Background jobs perform metadata-related work only.

Examples:

- Reminder scheduling
- Notification delivery
- Health recalculation
- Stale work detection
- Statistics
- Cleanup

No AI runs continuously in the background.

This keeps operational costs low and behavior predictable.

---

# Technology Stack

## Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- TanStack Query
- Zustand
- React Hook Form
- Zod
- TipTap

---

## Backend

- FastAPI
- SQLAlchemy
- Alembic
- Pydantic

---

## Database

- Neon PostgreSQL

---

## Authentication

- Better Auth

---

## Infrastructure

- Docker
- VPS
- Cloudflare Pages

---

# Design Principles

The architecture follows a few non-negotiable principles.

- FastAPI is the source of truth.
- PostgreSQL stores all structured data.
- Markdown stores documentation only.
- Metadata drives project organization.
- Relationships connect project knowledge.
- Rules monitor project health.
- AI is used only when reasoning is required.
- Simplicity is preferred over unnecessary complexity.
- Features should be easy to extend without redesigning the architecture.

---

# Future Scope

The first version intentionally focuses on structured project knowledge.

The following are outside the scope of the initial architecture:

- File storage
- Image management
- Rich media
- Whiteboards
- Real-time collaboration
- Dedicated graph databases
- Vector databases
- Message queues
- Distributed workers
- AI background agents
- Microservices

These capabilities can be added later without changing the project's core architectural principles.

---

# Guiding Principle

> **The project is not designed to help users manage tasks.**
>
> **It is designed to become the trusted memory and organizational system for every project.**

Everything in the architecture exists to support that goal.

```

This README reflects the architectural decisions you've made across the project discussions: the Digital Project Secretary vision, metadata-first design, knowledge graph, context system, Markdown content storage, deterministic rule engine, and selective AI usage. It intentionally omits lower-level implementation details (folder structures, API routes, database schema) and instead serves as the high-level architectural overview for the repository. It is based on the consolidated architecture and project philosophy discussed previously. :contentReference[oaicite:2]{index=0} :contentReference[oaicite:1]{index=1}
```
