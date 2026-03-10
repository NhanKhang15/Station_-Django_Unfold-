-- Tạo database (nếu chưa có)
CREATE DATABASE vehicle_inspection;
USE vehicle_inspection;

-- Tạo table STATIONS
CREATE TABLE stations (
    id BIGINT(20) NOT NULL AUTO_INCREMENT,
    
    station_code VARCHAR(20) NOT NULL,
    station_name VARCHAR(200) NOT NULL,
    
    address LONGTEXT NOT NULL,
    phone VARCHAR(20) NOT NULL,
    
    email VARCHAR(254) DEFAULT NULL,
    
    latitude DECIMAL(10,7) DEFAULT NULL,
    longitude DECIMAL(10,7) DEFAULT NULL,
    
    capacity INT(11) NOT NULL DEFAULT 10,
    daily_capacity INT(11) NOT NULL DEFAULT 50,
    
    working_hours VARCHAR(50) DEFAULT NULL,
    
    open_time TIME(6) DEFAULT NULL,
    close_time TIME(6) DEFAULT NULL,
    
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) 
        ON UPDATE CURRENT_TIMESTAMP(6),

    PRIMARY KEY (id),
    UNIQUE KEY station_code_unique (station_code)
);