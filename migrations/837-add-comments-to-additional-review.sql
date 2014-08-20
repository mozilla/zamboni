ALTER TABLE `additional_review`
    ADD COLUMN `comment` varchar(255) DEFAULT NULL,
    ADD COLUMN `reviewer_id` int(11) unsigned DEFAULT NULL,
    ADD KEY `additional_review_643ccd19` (`reviewer_id`),
    ADD CONSTRAINT `reviewer_id_refs_id_0ccff840` FOREIGN KEY (`reviewer_id`) REFERENCES `users` (`id`);
