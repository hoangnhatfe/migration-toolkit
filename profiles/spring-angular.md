# Stack Profile: Spring Boot 3 + Angular 19

## Source Stack
- Language: Any
- Framework: Any
- Database: PostgreSQL / MySQL / Oracle

## Target Stack

### Backend: Spring Boot 3.4+
- Java 21+ (or Kotlin)
- **Project structure** (Maven/Gradle):
  ```
  src/main/java/com/project/
  ├── config/
  ├── module/
  │   ├── auth/
  │   │   ├── AuthController.java
  │   │   ├── AuthService.java
  │   │   ├── dto/
  │   │   └── entity/
  │   ├── users/
  │   └── products/
  ├── common/              ← shared exceptions, utils, base classes
  └── security/
  ```
- **ORM**: Spring Data JPA + Hibernate, entities map existing tables
- **Validation**: Jakarta Validation annotations
- **Auth**: Spring Security + JWT (jjwt library)
- **Tests**: JUnit 5 + MockMvc + Testcontainers
- **API prefix**: `/api/v1/`
- **DTO pattern**: Request/Response DTOs, MapStruct for mapping

### Frontend: Angular 19
- TypeScript strict mode
- **Standalone components** (no NgModules)
- **Styling**: Tailwind CSS or Angular Material
- **State**: NgRx Signals or plain services
- **Forms**: Reactive Forms + custom validators
- **HTTP**: HttpClient with interceptors
- **File structure**:
  ```
  src/app/
  ├── core/               ← guards, interceptors, services
  ├── features/
  │   ├── auth/
  │   ├── dashboard/
  │   └── products/
  ├── shared/             ← components, pipes, directives
  └── models/
  ```

### Conventions
- **Java**: Google Java Style, records for DTOs where possible
- **TypeScript**: ESLint, strict null checks
- **Naming**: camelCase everywhere, PascalCase classes/components
