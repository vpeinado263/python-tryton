-- =====================================================================
-- Preparación de la carga de datos ficticios en GNU Health
-- Base: health50 | Solo lectura (únicamente SELECT y SHOW)
-- =====================================================================

SET default_transaction_read_only = on;
SHOW default_transaction_read_only;   -- debe devolver "on"


-- =====================================================================
-- PARTE A. Dónde se guardan el IDUP (PUID) y el DNI
-- =====================================================================

-- A1. Tablas relacionadas con identificadores.
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND (table_name ILIKE '%identif%' OR table_name ILIKE '%alternat%')
ORDER BY table_name;

-- A2. Columnas de la tabla de personas.
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'party_party'
ORDER BY ordinal_position;

-- A3. Valor del IDUP de los pacientes 1 y 2.
-- Si da error por el nombre de la columna "ref", buscar en A2 la columna
-- que corresponda al IDUP.
SELECT p.id AS id_paciente, pp.ref AS idup
FROM gnuhealth_patient p
JOIN party_party pp ON pp.id = p.party
WHERE p.id IN (1, 2);

-- A4. Tipos de identificadores cargados (DNI, pasaporte, etc.).
-- Si la tabla party_identifier no existe, revisar el resultado de A1.
SELECT type, count(*) AS cantidad
FROM party_identifier
GROUP BY type
ORDER BY cantidad DESC;


-- =====================================================================
-- PARTE B. Datos necesarios para planificar la carga
-- =====================================================================

-- B1. Columnas obligatorias (NOT NULL y sin valor por defecto) de las
-- tablas donde se cargarán registros.
SELECT table_name,
       string_agg(column_name || ' (' || data_type || ')', ', '
                  ORDER BY ordinal_position) AS obligatorias
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('gnuhealth_patient_evaluation', 'gnuhealth_patient_disease',
                     'gnuhealth_prescription_order', 'gnuhealth_prescription_line',
                     'gnuhealth_vaccination', 'gnuhealth_patient_lab_test')
  AND is_nullable = 'NO'
  AND column_default IS NULL
  AND column_name NOT IN ('id', 'create_date', 'create_uid', 'write_date', 'write_uid')
GROUP BY table_name
ORDER BY table_name;

-- B2. Profesionales disponibles para asignar a las evaluaciones.
SELECT id, code, party, main_specialty, institution
FROM gnuhealth_healthprofessional
ORDER BY id;

-- B3. Diagnósticos CIE-10 previstos para los perfiles de ejemplo.
-- Los códigos que no aparezcan en el resultado no existen en el catálogo.
SELECT code, name
FROM gnuhealth_pathology
WHERE code IN ('I10', 'E11', 'E11.9', 'E78.5', 'J45', 'M54.5', 'E66.9',
               'J06.9', 'J20.9', 'N39.0', 'F32.9', 'K29.7', 'Z00.1')
ORDER BY code;


-- =====================================================================
-- PARTE C. Base de datos y permisos (para trabajar sobre una copia)
-- =====================================================================

-- C1. Permisos del rol actual: se necesita rolcreatedb o rolsuper = true.
SELECT rolname, rolsuper, rolcreatedb
FROM pg_roles
WHERE rolname = current_user;

-- C2. Bases de datos existentes y su tamaño.
SELECT datname, pg_size_pretty(pg_database_size(datname)) AS tamano
FROM pg_database
WHERE NOT datistemplate
ORDER BY datname;
