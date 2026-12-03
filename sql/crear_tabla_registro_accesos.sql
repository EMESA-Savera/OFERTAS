/*
  Auditoría de autenticaciones completadas para OFERTAS.
  Usa la tabla transversal dbo.RegistroAccesos definida por la skill.
  FechaHora registra la hora local del servidor SQL.
*/

IF OBJECT_ID(N'dbo.RegistroAccesos', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.RegistroAccesos
    (
        IdRegistro     BIGINT IDENTITY(1,1) NOT NULL,
        UsuarioId      NVARCHAR(128) NOT NULL,
        NombreUsuario  NVARCHAR(200) NULL,
        NumOperario    NVARCHAR(50) NULL,
        Aplicacion     NVARCHAR(200) NOT NULL,
        FechaHora      DATETIME2(0) NOT NULL
            CONSTRAINT DF_RegistroAccesos_FechaHora DEFAULT (SYSDATETIME()),
        CONSTRAINT PK_RegistroAccesos PRIMARY KEY CLUSTERED (IdRegistro)
    );
END;
GO

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.RegistroAccesos')
      AND name = N'IX_RegistroAccesos_FechaHora'
)
BEGIN
    CREATE INDEX IX_RegistroAccesos_FechaHora
        ON dbo.RegistroAccesos (FechaHora DESC);
END;
GO

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.RegistroAccesos')
      AND name = N'IX_RegistroAccesos_Usuario_FechaHora'
)
BEGIN
    CREATE INDEX IX_RegistroAccesos_Usuario_FechaHora
        ON dbo.RegistroAccesos (UsuarioId, FechaHora DESC);
END;
GO
