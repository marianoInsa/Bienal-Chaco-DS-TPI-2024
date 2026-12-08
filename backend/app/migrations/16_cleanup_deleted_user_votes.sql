-- Votos de usuarios ya borrados no deben seguir contando en los agregados.
UPDATE Votos v
JOIN Usuarios u ON u.id = v.usuario_id
SET v.deleted_at = NOW()
WHERE u.deleted_at IS NOT NULL
  AND v.deleted_at IS NULL;
