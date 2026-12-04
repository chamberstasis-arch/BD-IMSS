-- Módulo 6: Farmacia

CREATE TABLE farmacia.farmacia (
    farmacia_id      SERIAL CONSTRAINT pk_farmacia PRIMARY KEY,
    unidad_medica_id INTEGER     CONSTRAINT uq_farmacia_unidad_medica UNIQUE
                     CONSTRAINT fk_farmacia_unidad_medica REFERENCES organizacion.unidad_medica,
    nombre           VARCHAR(80) NOT NULL,
    horario          VARCHAR(60)
);
COMMENT ON TABLE farmacia.farmacia IS '[ENTIDAD]';

CREATE TABLE farmacia.medicamento (
    medicamento_id     SERIAL CONSTRAINT pk_medicamento PRIMARY KEY,
    nombre             VARCHAR(120) NOT NULL,
    presentacion       VARCHAR(80)  NOT NULL,
    via_administracion VARCHAR(20)  NOT NULL CONSTRAINT ck_medicamento_via CHECK (via_administracion IN
                       ('oral', 'intravenosa', 'intramuscular', 'subcutanea', 'topica', 'inhalada', 'oftalmica',
                        'otica', 'rectal', 'sublingual')),
    CONSTRAINT uq_medicamento_nombre_presentacion UNIQUE (nombre, presentacion)
);
COMMENT ON TABLE farmacia.medicamento IS '[ENTIDAD] Catálogo';

CREATE TABLE farmacia.almacena (
    farmacia_id    INTEGER CONSTRAINT fk_almacena_farmacia REFERENCES farmacia.farmacia,
    medicamento_id INTEGER CONSTRAINT fk_almacena_medicamento REFERENCES farmacia.medicamento,
    CONSTRAINT pk_almacena PRIMARY KEY (farmacia_id, medicamento_id)
);
COMMENT ON TABLE farmacia.almacena IS '[PUENTE] Farmacia N:M Medicamento';
CREATE INDEX ix_almacena_medicamento_id ON farmacia.almacena (medicamento_id);

CREATE TABLE farmacia.receta (
    receta_id         SERIAL CONSTRAINT pk_receta PRIMARY KEY,
    cita_id           INTEGER     NOT NULL CONSTRAINT fk_receta_cita REFERENCES consulta.cita,
    farmacia_id       INTEGER     CONSTRAINT fk_receta_farmacia REFERENCES farmacia.farmacia,
    folio             VARCHAR(20) NOT NULL CONSTRAINT uq_receta_folio UNIQUE,
    fecha_expedicion  TIMESTAMP   NOT NULL CONSTRAINT ck_receta_expedicion CHECK (fecha_expedicion::date <= CURRENT_DATE),
    horas_limite      SMALLINT    NOT NULL CONSTRAINT ck_receta_horas CHECK (horas_limite > 0),
    fecha_hora_limite TIMESTAMP   GENERATED ALWAYS AS (fecha_expedicion + horas_limite * INTERVAL '1 hour') STORED,
    fecha_surtido     TIMESTAMP,
    CONSTRAINT ck_receta_surtido CHECK ((farmacia_id IS NULL) = (fecha_surtido IS NULL)),
    CONSTRAINT ck_receta_surtido_a_tiempo CHECK (fecha_surtido IS NULL OR
               (fecha_surtido >= fecha_expedicion AND fecha_surtido <= fecha_expedicion + horas_limite * INTERVAL '1 hour'))
);
COMMENT ON TABLE farmacia.receta IS '[ENTIDAD]';
CREATE INDEX ix_receta_cita_id ON farmacia.receta (cita_id);
CREATE INDEX ix_receta_farmacia_id ON farmacia.receta (farmacia_id);

CREATE TABLE farmacia.detalle_receta (
    detalle_receta_id SERIAL CONSTRAINT pk_detalle_receta PRIMARY KEY,
    receta_id         INTEGER     NOT NULL CONSTRAINT fk_detalle_receta_receta REFERENCES farmacia.receta ON DELETE CASCADE,
    medicamento_id    INTEGER     NOT NULL CONSTRAINT fk_detalle_receta_medicamento REFERENCES farmacia.medicamento,
    dosis             VARCHAR(40) NOT NULL,
    frecuencia        VARCHAR(40) NOT NULL,
    duracion_dias     SMALLINT    NOT NULL CONSTRAINT ck_detalle_receta_duracion CHECK (duracion_dias > 0),
    cantidad          SMALLINT    NOT NULL CONSTRAINT ck_detalle_receta_cantidad CHECK (cantidad > 0),
    cantidad_surtida  SMALLINT    NOT NULL,
    CONSTRAINT ck_detalle_receta_surtida CHECK (cantidad_surtida BETWEEN 0 AND cantidad),
    CONSTRAINT uq_detalle_receta_receta_medicamento UNIQUE (receta_id, medicamento_id)
);
COMMENT ON TABLE farmacia.detalle_receta IS '[ASOCIATIVA] Receta N:M Medicamento';
CREATE INDEX ix_detalle_receta_receta_id ON farmacia.detalle_receta (receta_id);
CREATE INDEX ix_detalle_receta_medicamento_id ON farmacia.detalle_receta (medicamento_id);
