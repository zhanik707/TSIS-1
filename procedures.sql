-- Процедура добавления/обновления контакта (Upsert)
CREATE OR REPLACE PROCEDURE upsert_contact(p_name VARCHAR, p_phone VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO phonebook (username) VALUES (p_name)
    ON CONFLICT (username) DO NOTHING;
END;
$$;

-- Процедура добавления телефона к контакту
CREATE OR REPLACE PROCEDURE add_phone(p_contact_name VARCHAR, p_phone VARCHAR, p_type VARCHAR)
LANGUAGE plpgsql AS $$
DECLARE v_id INT;
BEGIN
    SELECT id INTO v_id FROM phonebook WHERE username = p_contact_name;
    IF v_id IS NOT NULL THEN
        INSERT INTO phones (contact_id, phone, type) VALUES (v_id, p_phone, p_type);
    END IF;
END;
$$;

-- Функция поиска по ВСЕМ полям (имя, почта, все телефоны)
CREATE OR REPLACE FUNCTION search_contacts(p_query TEXT)
RETURNS TABLE(username VARCHAR, email VARCHAR, phones TEXT) AS $$
BEGIN
    RETURN QUERY 
    SELECT p.username, p.email, STRING_AGG(ph.phone, ', ')
    FROM phonebook p
    LEFT JOIN phones ph ON p.id = ph.contact_id
    WHERE p.username ILIKE '%' || p_query || '%'
       OR p.email ILIKE '%' || p_query || '%'
       OR ph.phone ILIKE '%' || p_query || '%'
    GROUP BY p.id;
END;
$$ LANGUAGE plpgsql;