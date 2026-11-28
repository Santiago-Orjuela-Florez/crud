-- Semillas de Datos Base en la base de datos

INSERT IGNORE INTO modalities (name, created_at, updated_at)
VALUES ('VIRTUAL', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('REMOTO', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('PRESENCIAL', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);

INSERT IGNORE INTO inscription_status (name, created_at, updated_at)
VALUES ('INSCRITO', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('APROBADO', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('RECHAZADO', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('CERTIFICADO', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);

INSERT IGNORE INTO roles (name, created_at, updated_at)
VALUES ('COORDINADOR', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('ADMIN', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('PROFESOR', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
       ('ESTUDIANTE', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);

-- Usuario administrador inicial (credenciales: admin@sistema.com / Admin1234!)
INSERT IGNORE INTO users (first_name, last_name, email, password_hash, verified_email_at, role_id, created_at, updated_at)
SELECT 'Admin',
       'Sistema',
       'admin@sistema.com',
       '$argon2id$v=19$m=65536,t=3,p=4$BCHmyoTnLPcugGKqKtamHA$BOYpZSCMjk+fQTqQI/xgwB2zOoLUcSJ5LoHaO7M/6uY',
       CURRENT_TIMESTAMP,
       r.id,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM roles r
WHERE r.name = 'ADMIN'
LIMIT 1;
