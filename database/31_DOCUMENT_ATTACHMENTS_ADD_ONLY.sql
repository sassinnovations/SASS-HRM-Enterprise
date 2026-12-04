-- One encrypted attachment per employee document register entry.
CREATE TABLE IF NOT EXISTS document_attachments (
 document_id BIGINT NOT NULL PRIMARY KEY,
 filename VARCHAR(130) NOT NULL,
 byte_count BIGINT NOT NULL,
 contents LONGBLOB NOT NULL,
 FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
