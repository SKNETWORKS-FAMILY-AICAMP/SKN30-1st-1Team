CREATE TABLE `region` (
  `region_code` varchar(255) PRIMARY KEY,
  `region_name` varchar(255)
);

CREATE TABLE `fuel` (
  `fuel_code` varchar(255) PRIMARY KEY,
  `fuel_name` varchar(255)
);

CREATE TABLE `car_type` (
  `type_code` varchar(255) PRIMARY KEY,
  `type_name` varchar(255)
);

CREATE TABLE `displacement` (
  `disp_code` varchar(255) PRIMARY KEY,
  `disp_name` varchar(255)
);

CREATE TABLE `purpose` (
  `purp_code` varchar(255) PRIMARY KEY,
  `purp_name` varchar(255)
);

CREATE TABLE `car_fuel_table` (
  `year` integer,
  `region_code` varchar(255),
  `fuel_code` varchar(255),
  `car_num` bigint,
  PRIMARY KEY (`year`, `region_code`, `fuel_code`)
);

CREATE TABLE `car_disp_table` (
  `year` integer,
  `region_code` varchar(255),
  `purp_code` varchar(255),
  `type_code` varchar(255),
  `disp_code` varchar(255),
  `car_num` bigint,
  PRIMARY KEY (`year`, `region_code`, `purp_code`, `type_code`, `disp_code`)
);

ALTER TABLE `car_fuel_table` ADD FOREIGN KEY (`region_code`) REFERENCES `region` (`region_code`);

ALTER TABLE `car_fuel_table` ADD FOREIGN KEY (`fuel_code`) REFERENCES `fuel` (`fuel_code`);

ALTER TABLE `car_disp_table` ADD FOREIGN KEY (`region_code`) REFERENCES `region` (`region_code`);

ALTER TABLE `car_disp_table` ADD FOREIGN KEY (`purp_code`) REFERENCES `purpose` (`purp_code`);

ALTER TABLE `car_disp_table` ADD FOREIGN KEY (`type_code`) REFERENCES `car_type` (`type_code`);

ALTER TABLE `car_disp_table` ADD FOREIGN KEY (`disp_code`) REFERENCES `displacement` (`disp_code`);
