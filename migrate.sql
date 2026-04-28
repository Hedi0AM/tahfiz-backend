-- ============================================================
-- Tahfiz AI — Database Migration Script
-- Run this in phpMyAdmin (SQL tab) to sync the existing
-- database with what the FastAPI backend expects.
-- ============================================================

USE `tahfiz_db`;

-- ──────────────────────────────────────────────
-- 1. USERS — add missing profile/streak columns
-- ──────────────────────────────────────────────
ALTER TABLE `users`
  ADD COLUMN `activity_level` VARCHAR(50) DEFAULT NULL AFTER `fitness_goal`,
  ADD COLUMN `streak` INT NOT NULL DEFAULT 0 AFTER `activity_level`,
  ADD COLUMN `last_activity_date` DATETIME DEFAULT NULL AFTER `streak`,
  ADD COLUMN `total_workouts` INT NOT NULL DEFAULT 0 AFTER `last_activity_date`;

-- ──────────────────────────────────────────────
-- 2. EXERCISES — rename url → video_url, add description & category
-- ──────────────────────────────────────────────
ALTER TABLE `exercises`
  CHANGE COLUMN `url` `video_url` VARCHAR(255) DEFAULT NULL,
  ADD COLUMN `description` VARCHAR(500) DEFAULT NULL AFTER `name`,
  ADD COLUMN `category` VARCHAR(50) DEFAULT NULL AFTER `difficulty`;

-- ──────────────────────────────────────────────
-- 3. PLAN_EXERCISES — add rest timer & ordering
-- ──────────────────────────────────────────────
ALTER TABLE `plan_exercises`
  ADD COLUMN `rest_seconds` INT NOT NULL DEFAULT 60 AFTER `reps`,
  ADD COLUMN `order_index` INT NOT NULL DEFAULT 0 AFTER `rest_seconds`;

-- ──────────────────────────────────────────────
-- 4. WORKOUT_PLANS — add plan_type & created_at
--    (keeps existing `name` column)
-- ──────────────────────────────────────────────
ALTER TABLE `workout_plans`
  ADD COLUMN `plan_type` VARCHAR(20) NOT NULL DEFAULT 'free' AFTER `calorie_goal`,
  ADD COLUMN `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP AFTER `name`;

-- ──────────────────────────────────────────────
-- 5. ACTIVITY_LOGS — add calories_burned
-- ──────────────────────────────────────────────
ALTER TABLE `activity_logs`
  ADD COLUMN `calories_burned` FLOAT DEFAULT 0.0 AFTER `sets`;

-- ──────────────────────────────────────────────
-- 6. LOCATIONS — add updated_at timestamp
-- ──────────────────────────────────────────────
ALTER TABLE `locations`
  ADD COLUMN `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP AFTER `timezone`;

-- ============================================================
-- Done! All tables now match the SQLAlchemy models.
-- ============================================================
