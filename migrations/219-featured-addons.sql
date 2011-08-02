CREATE TABLE `featured_addons` (
    `id` integer AUTO_INCREMENT NOT NULL PRIMARY KEY,
    `created` datetime NOT NULL,
    `modified` datetime NOT NULL,
    `addon_id` integer NOT NULL,
    `blurb` longtext NOT NULL,
    `image` varchar(200) NOT NULL,
    `locale` varchar(30) NOT NULL UNIQUE
);

ALTER TABLE `featured_addons` ADD CONSTRAINT `addon_id_refs_id_a94677f3` FOREIGN KEY (`addon_id`) REFERENCES `addons` (`id`);
CREATE INDEX `featured_addons_cc3d5937` ON `featured_addons` (`addon_id`);
