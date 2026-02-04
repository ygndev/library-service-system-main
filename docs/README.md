# Documentation

Report-ready docs for the Library Service System monorepo. Written in simple, student-like English.

## Contents

| File | Description |
|------|-------------|
| [architecture.md](architecture.md) | Monorepo layout, layered architecture (api → services → repositories → models → core), why we separate layers, patterns we use (Repository, Service layer, DI via FastAPI Depends), and SQLite / schema reset note. |
| [api_contract.md](api_contract.md) | All endpoints for Auth and Library services with short request/response examples. |
| [runbook.md](runbook.md) | How to run with Docker or locally, healthcheck URLs, how to run tests, how to reset the SQLite DB, and common troubleshooting. |

## PlantUML diagrams

Diagrams are in the **uml/** folder. You need a PlantUML renderer to view them as images.

### How to render PlantUML

**VS Code (recommended):**

1. Install the **PlantUML** extension (e.g. “PlantUML” by jebbs).
2. Install a Java runtime if the extension needs it (some versions bundle a renderer).
3. Open a `.puml` file and use the extension’s “Preview Current Diagram” (or the shortcut it shows, often `Alt+D`).

You can also use the [PlantUML online server](https://www.plantuml.com/plantuml/uml/) by pasting the file contents, or the `plantuml` CLI if you install it locally.

### Diagram files

| File | Description |
|------|-------------|
| [uml/use_case.puml](uml/use_case.puml) | Use case diagram. Actors: Member, Librarian. Actions: register/login, manage books, manage members, borrow/return, view loans. |
| [uml/class_diagram.puml](uml/class_diagram.puml) | Class diagram. Domain entities: Book, Member, Loan. Repository and service layers: BookRepository, MemberRepository, LoanRepository, BookService, MemberService, LoanService. |
| [uml/sequence_borrow.puml](uml/sequence_borrow.puml) | Sequence diagram for the borrow flow: API → Service → Repositories → DB, with book.available_copies decrement in one transaction. |
| [uml/sequence_return.puml](uml/sequence_return.puml) | Sequence diagram for the return flow: API → Service → Repositories → DB, with book.available_copies increment in one transaction. |
