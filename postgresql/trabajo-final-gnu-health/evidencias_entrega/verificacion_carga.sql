-- =====================================================================
-- Verificaciones de solo lectura previas a cargar datos de demostración
-- Base: health50 | Entorno: DBeaver (solo SELECT)
-- =====================================================================

SET default_transaction_read_only = on;
SHOW default_transaction_read_only;   -- debe devolver "on"


-- ---------------------------------------------------------------------
-- 1. ¿Dónde se podrían guardar los DNI? Filas de cada tabla de identificadores
-- ---------------------------------------------------------------------
-- Si ambas devuelven 0, hoy no hay ningún DNI cargado en la base.
SELECT 'party_identifier' AS tabla, count(*) AS filas
FROM party_identifier
UNION ALL
SELECT 'gnuhealth_person_alternative_identification', count(*)
FROM gnuhealth_person_alternative_identification;


-- ---------------------------------------------------------------------
-- 2. Columnas de esas dos tablas
-- ---------------------------------------------------------------------
-- Sirve para saber con qué columnas se guardaría un DNI (tipo y número).
SELECT table_name,
       string_agg(column_name || ' (' || data_type || ')', ', '
                  ORDER BY ordinal_position) AS columnas
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('party_identifier',
                     'gnuhealth_person_alternative_identification')
GROUP BY table_name
ORDER BY table_name;


-- ---------------------------------------------------------------------
-- 3. Identificadores de cada paciente y origen de los pacientes sin datos
-- ---------------------------------------------------------------------
-- idup_ref es la columna ref de party_party. Compará su valor con el IDUP
-- que muestra la lista del módulo para confirmar de dónde sale.
-- creado y sin_identificar ayudan a entender cómo aparecieron los ids 70 a 82.
SELECT p.id  AS id_paciente,
       pp.id AS id_persona,
       pp.ref  AS idup_ref,
       pp.code AS codigo_party,
       pp.alternative_identification AS tiene_id_alternativo,
       pp.unidentified               AS sin_identificar,
       pp.create_date::date          AS creado
FROM gnuhealth_patient p
JOIN party_party pp ON pp.id = p.party
ORDER BY p.id;


-- ---------------------------------------------------------------------
-- 4. Usuarios de Tryton
-- ---------------------------------------------------------------------
-- Se usará el usuario administrador como autor de los registros nuevos.
SELECT id, login
FROM res_user
ORDER BY id;


-- ---------------------------------------------------------------------
-- 5. Profesionales de la salud
-- ---------------------------------------------------------------------
-- Las evaluaciones nuevas se asignarán a estos profesionales.
SELECT id, code, party, main_specialty, institution
FROM gnuhealth_healthprofessional
ORDER BY id;
