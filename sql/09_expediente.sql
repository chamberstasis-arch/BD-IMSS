-- Módulo 9: Expediente clínico

CREATE TABLE expediente.expediente (
    expediente_id      SERIAL CONSTRAINT pk_expediente PRIMARY KEY,
    derechohabiente_id INTEGER    NOT NULL CONSTRAINT uq_expediente_derechohabiente UNIQUE
                       CONSTRAINT fk_expediente_derechohabiente REFERENCES derechohabiencia.derechohabiente,
    fecha_apertura     DATE       NOT NULL CONSTRAINT ck_expediente_apertura CHECK (fecha_apertura <= CURRENT_DATE),
    tipo_sangre        VARCHAR(3) CONSTRAINT ck_expediente_tipo_sangre CHECK (tipo_sangre IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'))
);
COMMENT ON TABLE expediente.expediente IS '[ENTIDAD] Uno por derechohabiente';

CREATE TABLE expediente.alergia_expediente (
    expediente_id INTEGER     CONSTRAINT fk_alergia_expediente_expediente REFERENCES expediente.expediente ON DELETE CASCADE,
    alergia       VARCHAR(80),
    CONSTRAINT pk_alergia_expediente PRIMARY KEY (expediente_id, alergia)
);
COMMENT ON TABLE expediente.alergia_expediente IS '[MULTIVALUADO] Expediente.alergias';

CREATE TABLE expediente.padecimiento_expediente (
    expediente_id INTEGER     CONSTRAINT fk_padecimiento_expediente_expediente REFERENCES expediente.expediente ON DELETE CASCADE,
    padecimiento  VARCHAR(80),
    CONSTRAINT pk_padecimiento_expediente PRIMARY KEY (expediente_id, padecimiento)
);
COMMENT ON TABLE expediente.padecimiento_expediente IS '[MULTIVALUADO] Expediente.padecimientos_cronicos';

CREATE TABLE expediente.tipo_nota (
    tipo_nota_id SERIAL CONSTRAINT pk_tipo_nota PRIMARY KEY,
    nombre       VARCHAR(40) NOT NULL CONSTRAINT uq_tipo_nota_nombre UNIQUE,
    contexto     VARCHAR(15) NOT NULL CONSTRAINT ck_tipo_nota_contexto CHECK (contexto IN ('consulta', 'urgencias'))
);
COMMENT ON TABLE expediente.tipo_nota IS '[ENTIDAD] Catálogo';

CREATE TABLE expediente.nota_medica (
    nota_medica_id  SERIAL CONSTRAINT pk_nota_medica PRIMARY KEY,
    expediente_id   INTEGER   NOT NULL CONSTRAINT fk_nota_medica_expediente REFERENCES expediente.expediente,
    tipo_nota_id    INTEGER   NOT NULL CONSTRAINT fk_nota_medica_tipo_nota REFERENCES expediente.tipo_nota,
    empleado_id     INTEGER   NOT NULL CONSTRAINT fk_nota_medica_empleado REFERENCES personal.empleado,
    fecha_hora      TIMESTAMP NOT NULL,
    sintomas        TEXT,
    diagnostico     TEXT      NOT NULL,
    pronostico      TEXT,
    recomendaciones TEXT
);
COMMENT ON TABLE expediente.nota_medica IS '[ENTIDAD] Supertipo de las notas';
CREATE INDEX ix_nota_medica_expediente_id ON expediente.nota_medica (expediente_id, fecha_hora);
CREATE INDEX ix_nota_medica_tipo_nota_id ON expediente.nota_medica (tipo_nota_id);
CREATE INDEX ix_nota_medica_empleado_id ON expediente.nota_medica (empleado_id);

CREATE TABLE expediente.nota_consulta (
    nota_medica_id      INTEGER CONSTRAINT pk_nota_consulta PRIMARY KEY
                        CONSTRAINT fk_nota_consulta_nota_medica REFERENCES expediente.nota_medica ON DELETE CASCADE,
    cita_id             INTEGER       NOT NULL CONSTRAINT fk_nota_consulta_cita REFERENCES consulta.cita,
    peso                NUMERIC(5, 2) CONSTRAINT ck_nota_consulta_peso CHECK (peso > 0 AND peso <= 400),
    talla               NUMERIC(3, 2) CONSTRAINT ck_nota_consulta_talla CHECK (talla BETWEEN 0.30 AND 2.50),
    presion_arterial    VARCHAR(7)    CONSTRAINT ck_nota_consulta_presion CHECK (presion_arterial ~ '^[0-9]{2,3}/[0-9]{2,3}$'),
    temperatura         NUMERIC(4, 1) CONSTRAINT ck_nota_consulta_temperatura CHECK (temperatura BETWEEN 30 AND 45),
    frecuencia_cardiaca SMALLINT      CONSTRAINT ck_nota_consulta_frecuencia CHECK (frecuencia_cardiaca BETWEEN 20 AND 250),
    glucosa             SMALLINT      CONSTRAINT ck_nota_consulta_glucosa CHECK (glucosa BETWEEN 10 AND 1000),
    saturacion_oxigeno  SMALLINT      CONSTRAINT ck_nota_consulta_saturacion CHECK (saturacion_oxigeno BETWEEN 0 AND 100),
    imc                 NUMERIC(5, 2) GENERATED ALWAYS AS (CASE WHEN talla > 0 THEN round(peso / (talla * talla), 2) END) STORED
);
COMMENT ON TABLE expediente.nota_consulta IS '[SUBTIPO] ES Nota_medica';
CREATE INDEX ix_nota_consulta_cita_id ON expediente.nota_consulta (cita_id);

CREATE TABLE expediente.nota_urgencia (
    nota_medica_id INTEGER CONSTRAINT pk_nota_urgencia PRIMARY KEY
                   CONSTRAINT fk_nota_urgencia_nota_medica REFERENCES expediente.nota_medica ON DELETE CASCADE,
    cita_id        INTEGER NOT NULL CONSTRAINT fk_nota_urgencia_urgencia REFERENCES consulta.urgencia
);
COMMENT ON TABLE expediente.nota_urgencia IS '[SUBTIPO] ES Nota_medica';
CREATE INDEX ix_nota_urgencia_cita_id ON expediente.nota_urgencia (cita_id);
