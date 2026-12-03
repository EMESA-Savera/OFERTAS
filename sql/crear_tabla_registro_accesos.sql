/*
  Auditoría de autenticaciones completadas para OFERTAS.
  FechaHora usa la hora local del servidor SQL, en línea con el resto de esta aplicación.
  La tabla pertenece al esquema ofertas; no se modifica dbo ni se añade una FK
  porque el esquema de general.usuarios es externo a este proyecto.
*/

IF SCHEMA_ID(N'ofertas') IS NULL
    THROW 50000, 'No existe el esquema ofertas en esta base de datos.', 1;
GO

IF OBJECT_ID(N'ofertas.registro_accesos', N'U') IS NULL
BEGIN
    CREATE TABLE [ofertas].[registro_accesos]
    (
        [id_registro] BIGINT IDENTITY(1,1) NOT NULL,
        [usuario_id] NVARCHAR(128) NOT NULL,
        [nombre_usuario] NVARCHAR(200) NULL,
        [num_operario] NVARCHAR(50) NULL,
        [aplicacion] NVARCHAR(200) NOT NULL,
        [fecha_hora] DATETIME2(0) NOT NULL
            CONSTRAINT [df_registro_accesos_fecha_hora] DEFAULT (SYSDATETIME()),
        CONSTRAINT [pk_registro_accesos] PRIMARY KEY CLUSTERED ([id_registro])
    );
END;
GO

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'ofertas.registro_accesos')
      AND name = N'ix_registro_accesos_fecha_hora'
)
BEGIN
    CREATE INDEX [ix_registro_accesos_fecha_hora]
        ON [ofertas].[registro_accesos] ([fecha_hora] DESC);
END;
GO

IF NOT EXISTS
(
    SELECT 1
    FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'ofertas.registro_accesos')
      AND name = N'ix_registro_accesos_usuario_fecha_hora'
)
BEGIN
    CREATE INDEX [ix_registro_accesos_usuario_fecha_hora]
        ON [ofertas].[registro_accesos] ([usuario_id], [fecha_hora] DESC);
END;
GO
