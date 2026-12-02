-- BD IMSS · generado a partir de IMSSv13.drawio
-- Un esquema por módulo del E-R.
CREATE EXTENSION IF NOT EXISTS btree_gist;   -- para las restricciones de exclusión (traslapes)

CREATE SCHEMA organizacion;
CREATE SCHEMA personal;
CREATE SCHEMA derechohabiencia;
CREATE SCHEMA afiliacion;
CREATE SCHEMA consulta;
CREATE SCHEMA farmacia;
CREATE SCHEMA laboratorio;
CREATE SCHEMA hospitalizacion;
CREATE SCHEMA expediente;
CREATE SCHEMA incapacidad;

COMMENT ON SCHEMA organizacion     IS 'Organización y unidades médicas';
COMMENT ON SCHEMA personal         IS 'Personal';
COMMENT ON SCHEMA derechohabiencia IS 'Derechohabiencia';
COMMENT ON SCHEMA afiliacion       IS 'Afiliación';
COMMENT ON SCHEMA consulta         IS 'Consulta y urgencias';
COMMENT ON SCHEMA farmacia         IS 'Farmacia';
COMMENT ON SCHEMA laboratorio      IS 'Laboratorio y gabinete';
COMMENT ON SCHEMA hospitalizacion  IS 'Hospitalización';
COMMENT ON SCHEMA expediente       IS 'Expediente clínico';
COMMENT ON SCHEMA incapacidad      IS 'Incapacidades';
