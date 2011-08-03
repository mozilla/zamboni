INSERT INTO waffle_switch (name, active) VALUES ('browserid-login', 0) ON DUPLICATE KEY UPDATE active = 0;
