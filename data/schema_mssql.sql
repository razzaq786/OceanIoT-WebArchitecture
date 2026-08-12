-- ================================================================
-- IoUTWeb: Target production schema (Microsoft SQL Server T-SQL)
-- This is the schema the production deployment targets. The
-- evaluation testbed in this repo runs an equivalent schema on
-- SQLite/Postgres for local, reproducible load testing (see
-- backend/models.py). Column types/constraints below map 1:1.
-- ================================================================

CREATE TABLE Location (
    LocationId      INT IDENTITY(1,1) PRIMARY KEY,
    Name            NVARCHAR(100) NOT NULL UNIQUE,
    Latitude        FLOAT NOT NULL,
    Longitude       FLOAT NOT NULL
);

CREATE TABLE Sensor (
    SensorId        INT IDENTITY(1,1) PRIMARY KEY,
    SensorCode      NVARCHAR(20) NOT NULL UNIQUE,   -- e.g. 'TEMP','DO','PH','SAL','TURB','CHL','SEA'
    DisplayName     NVARCHAR(100) NOT NULL,
    Unit            NVARCHAR(50) NOT NULL,
    LocationId      INT NOT NULL FOREIGN KEY REFERENCES Location(LocationId)
);

CREATE TABLE SiimNode (
    SiimId          NVARCHAR(30) PRIMARY KEY,        -- e.g. 'SIIM-ID_X'
    LocationId      INT NOT NULL FOREIGN KEY REFERENCES Location(LocationId)
);

-- High-volume time-series table. Clustered index on (SensorId, RecordedAt)
-- is the primary access path for both "current" and "historical" queries.
CREATE TABLE SensorReading (
    ReadingId       BIGINT IDENTITY(1,1) PRIMARY KEY,
    SensorId        INT NOT NULL FOREIGN KEY REFERENCES Sensor(SensorId),
    SiimId          NVARCHAR(30) NOT NULL FOREIGN KEY REFERENCES SiimNode(SiimId),
    RecordedAt      DATETIME2 NOT NULL,
    Value           FLOAT NOT NULL
);
CREATE INDEX IX_SensorReading_SensorTime ON SensorReading (SensorId, RecordedAt);

-- Materialized correlation results (analytics layer output), keyed so the
-- web/API layer can serve historical correlation queries without
-- recomputation (see CachedCorrelation algorithm, Section 4 of paper).
CREATE TABLE CorrelationResult (
    CorrelationId   BIGINT IDENTITY(1,1) PRIMARY KEY,
    PrimarySensorId INT NOT NULL FOREIGN KEY REFERENCES Sensor(SensorId),
    CorrSensorId    INT NOT NULL FOREIGN KEY REFERENCES Sensor(SensorId),
    LocationId      INT NOT NULL FOREIGN KEY REFERENCES Location(LocationId),
    DateRangeStart  DATETIME2 NOT NULL,
    DateRangeEnd    DATETIME2 NOT NULL,
    PearsonR        FLOAT NOT NULL,
    ComputedAt      DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE INDEX IX_Correlation_Lookup ON CorrelationResult (PrimarySensorId, CorrSensorId, LocationId);

-- API-tier request log used for the throughput / latency evaluation.
CREATE TABLE ApiRequestLog (
    RequestId       BIGINT IDENTITY(1,1) PRIMARY KEY,
    Endpoint        NVARCHAR(200) NOT NULL,
    RequestType     NVARCHAR(20) NOT NULL,   -- CURRENT | HISTORICAL | CORRELATION
    CacheHit        BIT NOT NULL DEFAULT 0,
    LatencyMs       FLOAT NOT NULL,
    RequestedAt     DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
