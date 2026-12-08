-- Recalcular todos los agregados para reparar datos historicos.
UPDATE Obras o
SET o.cant_votos = (
        SELECT COUNT(*)
        FROM Votos v
        WHERE v.obra_id = o.id
          AND v.deleted_at IS NULL
    ),
    o.puntaje_total = (
        SELECT COALESCE(SUM(v.estrellas), 0)
        FROM Votos v
        WHERE v.obra_id = o.id
          AND v.deleted_at IS NULL
    );
