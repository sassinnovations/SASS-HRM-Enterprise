-- Additive, private employee view defaults for six Employee Services modules.
CREATE TABLE IF NOT EXISTS employee_service_view_settings (
 employee_id BIGINT NOT NULL,
 module VARCHAR(16) NOT NULL,
 settings_json TEXT NOT NULL,
 PRIMARY KEY(employee_id,module),
 FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
