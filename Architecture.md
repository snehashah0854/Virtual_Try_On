```mermaid
graph TD
    User[User] -->|Uploads Photo| FE[Frontend: React (TypeScript) + Vite]
    User -->|Pastes Link| FE

    FE -->|HTTP (async)| API[Backend: FastAPI]

    subgraph "Backend Services (FastAPI)"
        API -->|calls| ScraperSvc[Scraper Service]
        API -->|calls| PreprocSvc[Preprocessing Service]
        API -->|calls| TryOnSvc[Try-On / Generative Service]
    end

    ScraperSvc -->|fetches| ClothImg[Cloth Image]
    PreprocSvc -->|removes background| Seg1[rembg / U-2 Net]
    ScraperSvc --> ClothImg

    subgraph "Data & Persistence"
        ClothImg --> ImageStore[Image Store / Cache]
        UserImg[User Image] --> ImageStore
        ImageStore --> Repository[Repository Layer]
    end

    FE -->|uploads photo| UserImg

    subgraph "Preprocessing Engine"
        UserImg -->|Removes Background| Seg1
        ClothImg -->|Removes Background| Seg2[rembg / U-2 Net]
        Seg1 --> CleanUser[Clean User Tensor]
        Seg2 --> CleanCloth[Clean Cloth Tensor]
    end

    CleanUser --> TryOnSvc
    CleanCloth --> TryOnSvc
    TryOnSvc -->|async AI calls| Gemini[Generative Core (Gemini / VTON model)]
    Gemini -->|Generates| Final[Final Try-On Image]
    Final -->|response| FE

    %% Design pattern note
    classDef svc fill:#f7f7f7,stroke:#333,stroke-width:1px
    class ScraperSvc,PreprocSvc,TryOnSvc svc

    %% Service-Repository pattern: services call repos for persistence
    Repository -->|read/write| ImageStore
```