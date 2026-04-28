-- ============================================================
-- Tahfiz AI — Migration V2: New tables + Seed Data
-- Run in phpMyAdmin SQL tab for tahfiz_db
-- ============================================================
USE `tahfiz_db`;

-- 1. Featured Plans table
CREATE TABLE IF NOT EXISTS `featured_plans` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) DEFAULT NULL,
  `creator_name` varchar(100) DEFAULT NULL,
  `creator_image_url` varchar(500) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `difficulty` varchar(50) DEFAULT NULL,
  `duration_weeks` int(11) DEFAULT 4,
  `category` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_featured_plans_id` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- 2. Featured Plan Exercises table
CREATE TABLE IF NOT EXISTS `featured_plan_exercises` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `featured_plan_id` int(11) DEFAULT NULL,
  `exercise_id` int(11) DEFAULT NULL,
  `day_of_week` varchar(20) DEFAULT NULL,
  `sets` int(11) DEFAULT NULL,
  `reps` int(11) DEFAULT NULL,
  `order_index` int(11) DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `featured_plan_id` (`featured_plan_id`),
  KEY `exercise_id` (`exercise_id`),
  CONSTRAINT `fpe_ibfk_1` FOREIGN KEY (`featured_plan_id`) REFERENCES `featured_plans` (`id`),
  CONSTRAINT `fpe_ibfk_2` FOREIGN KEY (`exercise_id`) REFERENCES `exercises` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- ============================================================
-- 3. Seed Exercises (30+)
-- ============================================================
INSERT INTO `exercises` (`name`, `description`, `video_url`, `difficulty`, `category`) VALUES
-- Chest
('Bench Press', 'Barbell bench press targeting chest, shoulders, triceps', 'https://youtu.be/rT7DgCr-3pg', 'Intermediate', 'Chest'),
('Incline Dumbbell Press', 'Upper chest focused pressing movement', 'https://youtu.be/8iPEnn-ltC8', 'Intermediate', 'Chest'),
('Chest Fly', 'Isolation movement for chest using dumbbells', 'https://youtu.be/eozdVDA78K0', 'Beginner', 'Chest'),
('Diamond Push Ups', 'Close-grip push ups for inner chest and triceps', 'https://youtu.be/J0DnG1_S3lg', 'Intermediate', 'Chest'),
-- Back
('Pull Ups', 'Bodyweight back exercise for lats and biceps', 'https://youtu.be/eGo4IYlbE5g', 'Intermediate', 'Back'),
('Barbell Rows', 'Compound rowing movement for back thickness', 'https://youtu.be/FWJR5Ve8bnQ', 'Intermediate', 'Back'),
('Lat Pulldown', 'Cable machine exercise targeting latissimus dorsi', 'https://youtu.be/CAwf7n6Luuc', 'Beginner', 'Back'),
('Deadlift', 'Full body compound lift emphasizing posterior chain', 'https://youtu.be/op9kVnSso6Q', 'Advanced', 'Back'),
-- Shoulders
('Overhead Press', 'Standing barbell press for shoulder development', 'https://youtu.be/_RlRDWO2jfg', 'Intermediate', 'Shoulders'),
('Lateral Raises', 'Isolation for side deltoids', 'https://youtu.be/3VcKaXpzqRo', 'Beginner', 'Shoulders'),
('Face Pulls', 'Rear delt and rotator cuff exercise', 'https://youtu.be/rep-qVOkqgk', 'Beginner', 'Shoulders'),
('Arnold Press', 'Rotational pressing movement for full shoulder', 'https://youtu.be/6Z15_WdXmVw', 'Intermediate', 'Shoulders'),
-- Arms
('Barbell Curl', 'Classic bicep building exercise', 'https://youtu.be/kwG2ipFRgFo', 'Beginner', 'Arms'),
('Tricep Dips', 'Bodyweight exercise for tricep development', 'https://youtu.be/0326dy_-CzM', 'Intermediate', 'Arms'),
('Hammer Curl', 'Brachialis and forearm focused curl', 'https://youtu.be/zC3nLlEvin4', 'Beginner', 'Arms'),
('Skull Crushers', 'Lying tricep extension', 'https://youtu.be/d_KZxkY_0cM', 'Intermediate', 'Arms'),
-- Legs
('Barbell Squats', 'King of leg exercises targeting quads and glutes', 'https://youtu.be/ultWZbUMPL8', 'Intermediate', 'Legs'),
('Leg Press', 'Machine-based quad dominant exercise', 'https://youtu.be/IZxyjW7MPJQ', 'Beginner', 'Legs'),
('Romanian Deadlift', 'Hamstring and glute focused hip hinge', 'https://youtu.be/7j-2w4-P14I', 'Intermediate', 'Legs'),
('Lunges', 'Unilateral leg exercise for balance and strength', 'https://youtu.be/QOVaHwm-Q6U', 'Beginner', 'Legs'),
('Calf Raises', 'Standing calf raises for lower leg', 'https://youtu.be/-M4-G8p8fmc', 'Beginner', 'Legs'),
('Leg Curl', 'Machine isolation for hamstrings', 'https://youtu.be/1Tq3QdYUuHs', 'Beginner', 'Legs'),
-- Core
('Crunches', 'Basic abdominal exercise', 'https://youtu.be/Xyd_fa5zoEU', 'Beginner', 'Core'),
('Hanging Leg Raise', 'Advanced core exercise targeting lower abs', 'https://youtu.be/hdng3Nm1x_E', 'Advanced', 'Core'),
('Russian Twist', 'Oblique focused rotational exercise', 'https://youtu.be/wkD8rjkodUI', 'Beginner', 'Core'),
('Ab Wheel Rollout', 'Advanced full core stability exercise', 'https://youtu.be/rqiTPEe0z0w', 'Advanced', 'Core'),
-- Cardio
('Burpees', 'Full body cardio and strength movement', 'https://youtu.be/dZgVxmf6jkA', 'Intermediate', 'Cardio'),
('Mountain Climbers', 'Dynamic plank-based cardio exercise', 'https://youtu.be/nmwgirgXLYM', 'Beginner', 'Cardio'),
('Jump Rope', 'Classic cardio exercise for coordination', 'https://youtu.be/u3zgHI8QnqE', 'Beginner', 'Cardio'),
('Box Jumps', 'Plyometric explosive power exercise', 'https://youtu.be/NBY9-kTuHEk', 'Intermediate', 'Cardio'),
('High Knees', 'Running in place with high knee drive', 'https://youtu.be/D0ekBO3Yl4E', 'Beginner', 'Cardio'),
('Jumping Jacks', 'Full body warm-up and cardio exercise', 'https://youtu.be/c4DAnQ6DtF8', 'Beginner', 'Cardio');

-- ============================================================
-- 4. Seed Nutrition / Food Database (50+)
-- ============================================================
INSERT INTO `nutrition` (`name`, `calories`, `protein`, `carbs`, `fats`, `serving_size`, `category`, `image_url`) VALUES
-- Proteins
('Chicken Breast (Grilled)', 165, 31, 0, 3.6, '100g', 'Protein', 'https://images.unsplash.com/photo-1604503468506-a8da13d82791?w=400'),
('Salmon Fillet', 208, 20, 0, 13, '100g', 'Protein', 'https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=400'),
('Eggs (2 large)', 143, 13, 1, 10, '2 eggs', 'Protein', 'https://images.unsplash.com/photo-1582169296194-e4d644c48063?w=400'),
('Ground Beef (lean)', 250, 26, 0, 15, '100g', 'Protein', 'https://images.unsplash.com/photo-1602473812169-36a0e5d8bf5c?w=400'),
('Tuna (canned)', 116, 26, 0, 1, '100g', 'Protein', 'https://images.unsplash.com/photo-1626645738196-c2a7c87a8f58?w=400'),
('Turkey Breast', 135, 30, 0, 1, '100g', 'Protein', 'https://images.unsplash.com/photo-1574672280600-4accfa404237?w=400'),
('Greek Yogurt', 100, 17, 6, 0.7, '170g', 'Protein', 'https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400'),
('Cottage Cheese', 98, 11, 3.4, 4.3, '100g', 'Protein', 'https://images.unsplash.com/photo-1621263764928-df1444c5e859?w=400'),
('Whey Protein Shake', 120, 24, 3, 1, '1 scoop', 'Protein', 'https://images.unsplash.com/photo-1593095948071-474c5cc2c914?w=400'),
-- Grains & Carbs
('White Rice (cooked)', 130, 2.7, 28, 0.3, '100g', 'Grains', 'https://images.unsplash.com/photo-1516684732162-798a0062be99?w=400'),
('Brown Rice (cooked)', 112, 2.6, 24, 0.9, '100g', 'Grains', 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400'),
('Oatmeal', 154, 5, 27, 2.5, '100g', 'Grains', 'https://images.unsplash.com/photo-1517673132405-a56a62b18caf?w=400'),
('Whole Wheat Bread', 247, 13, 41, 3.4, '100g', 'Grains', 'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400'),
('Pasta (cooked)', 131, 5, 25, 1.1, '100g', 'Grains', 'https://images.unsplash.com/photo-1551462147-ff29053bfc14?w=400'),
('Sweet Potato', 86, 1.6, 20, 0.1, '100g', 'Grains', 'https://images.unsplash.com/photo-1596097635092-6cfe3ec4895c?w=400'),
('Quinoa', 120, 4.4, 21, 1.9, '100g', 'Grains', 'https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400'),
-- Fruits
('Banana', 89, 1.1, 23, 0.3, '1 medium', 'Fruits', 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400'),
('Apple', 52, 0.3, 14, 0.2, '1 medium', 'Fruits', 'https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400'),
('Orange', 47, 0.9, 12, 0.1, '1 medium', 'Fruits', 'https://images.unsplash.com/photo-1582979512210-99b6a53386f9?w=400'),
('Strawberries', 32, 0.7, 7.7, 0.3, '100g', 'Fruits', 'https://images.unsplash.com/photo-1464965911861-746a04b4bca6?w=400'),
('Blueberries', 57, 0.7, 14, 0.3, '100g', 'Fruits', 'https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=400'),
('Watermelon', 30, 0.6, 8, 0.2, '100g', 'Fruits', 'https://images.unsplash.com/photo-1563114773-84221bd62daa?w=400'),
('Dates', 277, 1.8, 75, 0.2, '100g', 'Fruits', 'https://images.unsplash.com/photo-1593904308879-0cd3e5e8f89d?w=400'),
-- Vegetables
('Broccoli', 34, 2.8, 7, 0.4, '100g', 'Vegetables', 'https://images.unsplash.com/photo-1459411552884-841db9b3cc2a?w=400'),
('Spinach', 23, 2.9, 3.6, 0.4, '100g', 'Vegetables', 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400'),
('Avocado', 160, 2, 9, 15, '100g', 'Vegetables', 'https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?w=400'),
('Tomato', 18, 0.9, 3.9, 0.2, '1 medium', 'Vegetables', 'https://images.unsplash.com/photo-1546470427-0d4db154ceb8?w=400'),
('Cucumber', 15, 0.7, 3.6, 0.1, '100g', 'Vegetables', 'https://images.unsplash.com/photo-1449300079323-02e209d9d3a6?w=400'),
-- Dairy
('Whole Milk', 61, 3.2, 4.8, 3.3, '100ml', 'Dairy', 'https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400'),
('Cheddar Cheese', 403, 25, 1.3, 33, '100g', 'Dairy', 'https://images.unsplash.com/photo-1618164436241-4473940d1f5c?w=400'),
-- Nuts & Seeds
('Almonds', 579, 21, 22, 50, '100g', 'Nuts', 'https://images.unsplash.com/photo-1508061253366-f7da158b6d46?w=400'),
('Peanut Butter', 588, 25, 20, 50, '100g', 'Nuts', 'https://images.unsplash.com/photo-1601493700631-2b16ec4b4716?w=400'),
('Walnuts', 654, 15, 14, 65, '100g', 'Nuts', 'https://images.unsplash.com/photo-1604431696980-07e518647610?w=400'),
-- Snacks & Other
('Protein Bar', 220, 20, 25, 8, '1 bar (60g)', 'Snacks', 'https://images.unsplash.com/photo-1622484212850-eb596d769edc?w=400'),
('Dark Chocolate (70%)', 598, 8, 46, 43, '100g', 'Snacks', 'https://images.unsplash.com/photo-1481391319762-47dff72954d9?w=400'),
('Hummus', 166, 8, 14, 10, '100g', 'Snacks', 'https://images.unsplash.com/photo-1577805947697-89e18249d767?w=400'),
-- Tunisian Foods
('Couscous', 176, 6, 36, 0.6, '100g', 'Grains', 'https://images.unsplash.com/photo-1585996839094-fb1d5ff51a89?w=400'),
('Brik (Tuna)', 220, 12, 18, 12, '1 piece', 'Snacks', 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400'),
('Lablabi', 180, 9, 27, 5, '1 bowl', 'Grains', 'https://images.unsplash.com/photo-1547592166-23ac45744acd?w=400'),
('Mechouia Salad', 95, 2, 8, 7, '100g', 'Vegetables', 'https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=400'),
('Harissa', 45, 2, 8, 1, '1 tbsp', 'Snacks', 'https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=400'),
('Olive Oil', 884, 0, 0, 100, '100ml', 'Snacks', 'https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400');

-- ============================================================
-- 5. Seed Featured / Influencer Plans
-- ============================================================
INSERT INTO `featured_plans` (`name`, `creator_name`, `creator_image_url`, `description`, `difficulty`, `duration_weeks`, `category`) VALUES
('The Golden Six', 'Arnold Schwarzenegger', 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Arnold_Schwarzenegger_2023.jpg/440px-Arnold_Schwarzenegger_2023.jpg', 'Arnold''s classic beginner routine focusing on compound lifts that built the foundation of his legendary physique.', 'Intermediate', 12, 'Bodybuilding'),
('Thor Workout', 'Chris Hemsworth', 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e8/Chris_Hemsworth_by_Gage_Skidmore_2_%28cropped%29.jpg/440px-Chris_Hemsworth_by_Gage_Skidmore_2_%28cropped%29.jpg', 'The superhero training program combining heavy lifts with functional training used to prepare for the Thor films.', 'Advanced', 8, 'Athletic'),
('Iron Paradise', 'Dwayne Johnson', 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1f/Dwayne_Johnson_2014_%28cropped%29.jpg/440px-Dwayne_Johnson_2014_%28cropped%29.jpg', 'The Rock''s legendary 6-day split focusing on high volume and intensity. Wake up at 4am and get after it.', 'Advanced', 12, 'Bodybuilding'),
('Cant Hurt Me', 'David Goggins', 'https://upload.wikimedia.org/wikipedia/commons/thumb/4/45/David_Goggins_in_2018.jpg/440px-David_Goggins_in_2018.jpg', 'Extreme endurance program inspired by the toughest man alive. Push past your limits with running, calisthenics, and mental toughness.', 'Advanced', 8, 'Endurance'),
('CR7 Athletic Plan', 'Cristiano Ronaldo', 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8c/Cristiano_Ronaldo_2018.jpg/440px-Cristiano_Ronaldo_2018.jpg', 'The athletic training regimen of one of the greatest footballers. Explosive power, agility, and core strength.', 'Intermediate', 6, 'Athletic'),
('Iron Mike Routine', 'Mike Tyson', 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Mike_Tyson_2019_by_Glenn_Francis.jpg/440px-Mike_Tyson_2019_by_Glenn_Francis.jpg', 'The legendary boxer''s training routine. 2000 sit-ups, 500 pushups, heavy bag work and explosive cardio.', 'Advanced', 8, 'Boxing'),
('Aesthetic V-Taper', 'Zyzz', 'https://i.imgur.com/QKjGFXl.jpg', 'The iconic aesthetic split that defined a generation. Focus on shoulders, chest, and creating the perfect V-taper physique.', 'Intermediate', 10, 'Bodybuilding'),
('Science-Based PPL', 'Jeff Nippard', 'https://yt3.googleusercontent.com/ytc/AIdro_lkwXPJCBh2VXxCfRcSRkx8hxZZECCbcADOp20P=s900-c-k-c0x00ffffff-no-rj', 'Evidence-based Push/Pull/Legs program optimized for hypertrophy using the latest exercise science research.', 'Intermediate', 12, 'Bodybuilding');

-- ============================================================
-- Done! Tables created and seed data inserted.
-- ============================================================
COMMIT;
