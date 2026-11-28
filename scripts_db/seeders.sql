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

-- Usuario ADMIN inicial (admin@sistema.com / Admin1234!)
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

-- Usuario COORDINADOR de prueba (coordinador@sistema.com / Coord1234!)
INSERT IGNORE INTO users (first_name, last_name, email, phone, password_hash, verified_email_at, role_id, created_at, updated_at)
SELECT 'Laura',
       'Mendoza',
       'coordinador@sistema.com',
       '3001112233',
       '$argon2id$v=19$m=65536,t=3,p=4$fXwfixwQ2hF53mpY1WUoeQ$BiUFavAjyFzDhzRkc4KkGCgz0CGEPFFTQKHipzB0qtM',
       CURRENT_TIMESTAMP,
       r.id,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM roles r
WHERE r.name = 'COORDINADOR'
LIMIT 1;

-- Usuario PROFESOR de prueba (profesor@sistema.com / Profe1234!)
INSERT IGNORE INTO users (first_name, last_name, email, phone, password_hash, verified_email_at, role_id, created_at, updated_at)
SELECT 'Ricardo',
       'Navarro',
       'profesor@sistema.com',
       '3002223344',
       '$argon2id$v=19$m=65536,t=3,p=4$Mf96qoj9/K+jerslEqeDZQ$aIvrZFXva2hL35zxtbNsYUq8i+wgvfn5eYMaebVVNbM',
       CURRENT_TIMESTAMP,
       r.id,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM roles r
WHERE r.name = 'PROFESOR'
LIMIT 1;

-- Usuario ESTUDIANTE de prueba (estudiante@sistema.com / Estud1234!)
INSERT IGNORE INTO users (first_name, last_name, email, phone, password_hash, verified_email_at, role_id, created_at, updated_at)
SELECT 'Sofía',
       'Ramírez',
       'estudiante@sistema.com',
       '3003334455',
       '$argon2id$v=19$m=65536,t=3,p=4$brhUe0KVPywKl8x0gvSW3A$YRTPoQsIk9f//W8mJ6ENAgnudevk7BIJiNmfmEbj1ck',
       CURRENT_TIMESTAMP,
       r.id,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM roles r
WHERE r.name = 'ESTUDIANTE'
LIMIT 1;

-- Cursos iniciales asignados al profesor de prueba (idempotentes)
INSERT INTO courses (name, modality_id, teacher_id, duration, quota, created_at, updated_at)
SELECT 'Desarrollo Web con React y FastAPI',
       m.id,
       u.id,
       40,
       25,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM modalities m
JOIN users u ON u.email = 'profesor@sistema.com'
WHERE m.name = 'VIRTUAL'
  AND NOT EXISTS (SELECT 1 FROM courses WHERE name = 'Desarrollo Web con React y FastAPI')
LIMIT 1;

INSERT INTO courses (name, modality_id, teacher_id, duration, quota, created_at, updated_at)
SELECT 'Bases de Datos Relacionales con MySQL',
       m.id,
       u.id,
       32,
       20,
       CURRENT_TIMESTAMP,
       CURRENT_TIMESTAMP
FROM modalities m
JOIN users u ON u.email = 'profesor@sistema.com'
WHERE m.name = 'PRESENCIAL'
  AND NOT EXISTS (SELECT 1 FROM courses WHERE name = 'Bases de Datos Relacionales con MySQL')
LIMIT 1;
