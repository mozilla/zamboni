ALTER TABLE `users` ADD COLUMN `source` VARCHAR(10) NOT NULL DEFAULT 'unknown';

-- if you know a user record came from BrowserID, set the 'source' to 'bid'

UPDATE `users` SET `source`='bid' WHERE `password`='' and `notes`='__market__';
