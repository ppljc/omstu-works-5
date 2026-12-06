-- Миграция 2026-11-24: полный набор характеристик ТС (как в ПТС) + тип ТС
-- Выполнить на СУЩЕСТВУЮЩЕЙ базе garage:
--   psql -U postgres -d garage -f database/migration-2026-11-24.sql

ALTER TABLE "Cars"
    ADD COLUMN IF NOT EXISTS "Type"               character varying(20) NOT NULL DEFAULT 'Car',
    ADD COLUMN IF NOT EXISTS "Category"           character varying(5)  NOT NULL DEFAULT 'B',
    ADD COLUMN IF NOT EXISTS "EngineModel"        character varying(100) NULL,
    ADD COLUMN IF NOT EXISTS "EngineNumber"       character varying(100) NULL,
    ADD COLUMN IF NOT EXISTS "ChassisNumber"      character varying(100) NULL,
    ADD COLUMN IF NOT EXISTS "BodyNumber"         character varying(100) NULL,
    ADD COLUMN IF NOT EXISTS "BodyColor"          character varying(50)  NULL,
    ADD COLUMN IF NOT EXISTS "MaxMassKg"          integer NULL,
    ADD COLUMN IF NOT EXISTS "CurbWeightKg"       integer NULL,
    ADD COLUMN IF NOT EXISTS "ManufactureCountry" character varying(50)  NULL,
    ADD COLUMN IF NOT EXISTS "ExportCountry"      character varying(50)  NULL,
    ADD COLUMN IF NOT EXISTS "EuroClass"          integer NULL;

-- Объём двигателя: литры (real) -> куб. см (integer)
ALTER TABLE "Cars" ADD COLUMN IF NOT EXISTS "EngineVolumeCc" integer NULL;
UPDATE "Cars"
SET "EngineVolumeCc" = CAST(ROUND("EngineVolume" * 1000) AS integer)
WHERE "EngineVolume" IS NOT NULL AND "EngineVolumeCc" IS NULL;
ALTER TABLE "Cars" DROP COLUMN IF EXISTS "EngineVolume";
