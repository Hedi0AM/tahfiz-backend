-- Tahfiz AI — Seed Featured Plan Exercises
-- Run AFTER migrate_v2.sql
USE `tahfiz_db`;

-- Add missing columns if not present
ALTER TABLE `exercises` ADD COLUMN IF NOT EXISTS `description` text DEFAULT NULL;
ALTER TABLE `exercises` ADD COLUMN IF NOT EXISTS `category` varchar(50) DEFAULT NULL;
ALTER TABLE `exercises` ADD COLUMN IF NOT EXISTS `video_url` varchar(255) DEFAULT NULL;
ALTER TABLE `users` ADD COLUMN IF NOT EXISTS `activity_level` varchar(50) DEFAULT NULL;
ALTER TABLE `users` ADD COLUMN IF NOT EXISTS `streak` int(11) DEFAULT 0;
ALTER TABLE `users` ADD COLUMN IF NOT EXISTS `last_activity_date` datetime DEFAULT NULL;
ALTER TABLE `users` ADD COLUMN IF NOT EXISTS `total_workouts` int(11) DEFAULT 0;
ALTER TABLE `plan_exercises` ADD COLUMN IF NOT EXISTS `rest_seconds` int(11) DEFAULT 60;
ALTER TABLE `plan_exercises` ADD COLUMN IF NOT EXISTS `order_index` int(11) DEFAULT 0;
ALTER TABLE `workout_plans` ADD COLUMN IF NOT EXISTS `plan_type` varchar(20) DEFAULT 'free';
ALTER TABLE `workout_plans` ADD COLUMN IF NOT EXISTS `created_at` datetime DEFAULT NULL;

-- Copy url to video_url if video_url is empty
UPDATE `exercises` SET `video_url` = `url` WHERE `video_url` IS NULL AND `url` IS NOT NULL;

-- Seed featured plan exercises (Arnold - plan 1)
INSERT INTO `featured_plan_exercises` (`featured_plan_id`, `exercise_id`, `day_of_week`, `sets`, `reps`, `order_index`) VALUES
(1, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Monday', 4, 10, 1),
(1, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Monday', 3, 10, 2),
(1, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Monday', 3, 10, 3),
(1, (SELECT id FROM exercises WHERE name='Overhead Press' LIMIT 1), 'Wednesday', 4, 10, 1),
(1, (SELECT id FROM exercises WHERE name='Barbell Rows' LIMIT 1), 'Wednesday', 3, 10, 2),
(1, (SELECT id FROM exercises WHERE name='Deadlift' LIMIT 1), 'Wednesday', 3, 5, 3),
(1, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Friday', 4, 10, 1),
(1, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Friday', 3, 10, 2),
(1, (SELECT id FROM exercises WHERE name='Barbell Curl' LIMIT 1), 'Friday', 3, 10, 3),
-- Thor (plan 2)
(2, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Monday', 5, 8, 1),
(2, (SELECT id FROM exercises WHERE name='Incline Dumbbell Press' LIMIT 1), 'Monday', 4, 10, 2),
(2, (SELECT id FROM exercises WHERE name='Tricep Dips' LIMIT 1), 'Monday', 3, 12, 3),
(2, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Wednesday', 5, 8, 1),
(2, (SELECT id FROM exercises WHERE name='Barbell Rows' LIMIT 1), 'Wednesday', 4, 10, 2),
(2, (SELECT id FROM exercises WHERE name='Deadlift' LIMIT 1), 'Wednesday', 4, 6, 3),
(2, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Friday', 5, 8, 1),
(2, (SELECT id FROM exercises WHERE name='Leg Press' LIMIT 1), 'Friday', 4, 10, 2),
(2, (SELECT id FROM exercises WHERE name='Lunges' LIMIT 1), 'Friday', 3, 12, 3),
-- The Rock (plan 3)
(3, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Monday', 4, 12, 1),
(3, (SELECT id FROM exercises WHERE name='Incline Dumbbell Press' LIMIT 1), 'Monday', 4, 12, 2),
(3, (SELECT id FROM exercises WHERE name='Chest Fly' LIMIT 1), 'Monday', 3, 15, 3),
(3, (SELECT id FROM exercises WHERE name='Barbell Rows' LIMIT 1), 'Tuesday', 4, 12, 1),
(3, (SELECT id FROM exercises WHERE name='Lat Pulldown' LIMIT 1), 'Tuesday', 4, 12, 2),
(3, (SELECT id FROM exercises WHERE name='Deadlift' LIMIT 1), 'Tuesday', 3, 10, 3),
(3, (SELECT id FROM exercises WHERE name='Overhead Press' LIMIT 1), 'Wednesday', 4, 12, 1),
(3, (SELECT id FROM exercises WHERE name='Lateral Raises' LIMIT 1), 'Wednesday', 4, 15, 2),
(3, (SELECT id FROM exercises WHERE name='Face Pulls' LIMIT 1), 'Wednesday', 3, 15, 3),
(3, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Thursday', 4, 12, 1),
(3, (SELECT id FROM exercises WHERE name='Leg Press' LIMIT 1), 'Thursday', 4, 12, 2),
(3, (SELECT id FROM exercises WHERE name='Calf Raises' LIMIT 1), 'Thursday', 4, 20, 3),
-- Goggins (plan 4)
(4, (SELECT id FROM exercises WHERE name='Burpees' LIMIT 1), 'Monday', 5, 20, 1),
(4, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Monday', 5, 15, 2),
(4, (SELECT id FROM exercises WHERE name='Mountain Climbers' LIMIT 1), 'Monday', 4, 30, 3),
(4, (SELECT id FROM exercises WHERE name='Crunches' LIMIT 1), 'Monday', 5, 50, 4),
(4, (SELECT id FROM exercises WHERE name='Jump Rope' LIMIT 1), 'Wednesday', 5, 100, 1),
(4, (SELECT id FROM exercises WHERE name='Box Jumps' LIMIT 1), 'Wednesday', 4, 20, 2),
(4, (SELECT id FROM exercises WHERE name='High Knees' LIMIT 1), 'Wednesday', 4, 50, 3),
(4, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Friday', 5, 15, 1),
(4, (SELECT id FROM exercises WHERE name='Lunges' LIMIT 1), 'Friday', 4, 20, 2),
(4, (SELECT id FROM exercises WHERE name='Hanging Leg Raise' LIMIT 1), 'Friday', 4, 15, 3),
-- CR7 (plan 5)
(5, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Monday', 4, 10, 1),
(5, (SELECT id FROM exercises WHERE name='Box Jumps' LIMIT 1), 'Monday', 4, 12, 2),
(5, (SELECT id FROM exercises WHERE name='Lunges' LIMIT 1), 'Monday', 3, 15, 3),
(5, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Wednesday', 4, 10, 1),
(5, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Wednesday', 4, 10, 2),
(5, (SELECT id FROM exercises WHERE name='Crunches' LIMIT 1), 'Wednesday', 4, 30, 3),
(5, (SELECT id FROM exercises WHERE name='High Knees' LIMIT 1), 'Friday', 4, 30, 1),
(5, (SELECT id FROM exercises WHERE name='Burpees' LIMIT 1), 'Friday', 3, 15, 2),
(5, (SELECT id FROM exercises WHERE name='Jump Rope' LIMIT 1), 'Friday', 3, 100, 3),
-- Tyson (plan 6)
(6, (SELECT id FROM exercises WHERE name='Crunches' LIMIT 1), 'Monday', 10, 50, 1),
(6, (SELECT id FROM exercises WHERE name='Tricep Dips' LIMIT 1), 'Monday', 5, 30, 2),
(6, (SELECT id FROM exercises WHERE name='Burpees' LIMIT 1), 'Monday', 5, 20, 3),
(6, (SELECT id FROM exercises WHERE name='Jump Rope' LIMIT 1), 'Wednesday', 6, 100, 1),
(6, (SELECT id FROM exercises WHERE name='Mountain Climbers' LIMIT 1), 'Wednesday', 5, 30, 2),
(6, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Wednesday', 5, 15, 3),
-- Zyzz (plan 7)
(7, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Monday', 4, 10, 1),
(7, (SELECT id FROM exercises WHERE name='Incline Dumbbell Press' LIMIT 1), 'Monday', 3, 12, 2),
(7, (SELECT id FROM exercises WHERE name='Chest Fly' LIMIT 1), 'Monday', 3, 12, 3),
(7, (SELECT id FROM exercises WHERE name='Lateral Raises' LIMIT 1), 'Monday', 4, 15, 4),
(7, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Wednesday', 4, 10, 1),
(7, (SELECT id FROM exercises WHERE name='Barbell Rows' LIMIT 1), 'Wednesday', 3, 10, 2),
(7, (SELECT id FROM exercises WHERE name='Barbell Curl' LIMIT 1), 'Wednesday', 3, 12, 3),
(7, (SELECT id FROM exercises WHERE name='Hammer Curl' LIMIT 1), 'Wednesday', 3, 12, 4),
(7, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Friday', 4, 10, 1),
(7, (SELECT id FROM exercises WHERE name='Romanian Deadlift' LIMIT 1), 'Friday', 3, 10, 2),
(7, (SELECT id FROM exercises WHERE name='Leg Curl' LIMIT 1), 'Friday', 3, 12, 3),
(7, (SELECT id FROM exercises WHERE name='Calf Raises' LIMIT 1), 'Friday', 4, 15, 4),
-- Jeff Nippard PPL (plan 8)
(8, (SELECT id FROM exercises WHERE name='Bench Press' LIMIT 1), 'Monday', 4, 8, 1),
(8, (SELECT id FROM exercises WHERE name='Overhead Press' LIMIT 1), 'Monday', 3, 10, 2),
(8, (SELECT id FROM exercises WHERE name='Skull Crushers' LIMIT 1), 'Monday', 3, 12, 3),
(8, (SELECT id FROM exercises WHERE name='Lateral Raises' LIMIT 1), 'Monday', 4, 15, 4),
(8, (SELECT id FROM exercises WHERE name='Deadlift' LIMIT 1), 'Tuesday', 3, 5, 1),
(8, (SELECT id FROM exercises WHERE name='Pull Ups' LIMIT 1), 'Tuesday', 4, 8, 2),
(8, (SELECT id FROM exercises WHERE name='Barbell Rows' LIMIT 1), 'Tuesday', 3, 10, 3),
(8, (SELECT id FROM exercises WHERE name='Barbell Curl' LIMIT 1), 'Tuesday', 3, 12, 4),
(8, (SELECT id FROM exercises WHERE name='Barbell Squats' LIMIT 1), 'Wednesday', 4, 8, 1),
(8, (SELECT id FROM exercises WHERE name='Romanian Deadlift' LIMIT 1), 'Wednesday', 3, 10, 2),
(8, (SELECT id FROM exercises WHERE name='Leg Press' LIMIT 1), 'Wednesday', 3, 12, 3),
(8, (SELECT id FROM exercises WHERE name='Calf Raises' LIMIT 1), 'Wednesday', 4, 15, 4);

COMMIT;
