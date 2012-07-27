ALTER TABLE `users` ADD COLUMN `source` CHAR(1) NOT NULL DEFAULT 'u';

-- if you know a user record came from BrowserID, set the 'source' to 'b'

UPDATE `users` SET `source`='b' WHERE `password`='' and `notes`='__market__';
