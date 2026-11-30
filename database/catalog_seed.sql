SET client_encoding TO 'UTF8';

\copy product(article, name, uom, price, supplier, manufacturer, category, discount, amount, description, photo) FROM 'tables/Tovar.csv' WITH (FORMAT csv, DELIMITER ';', HEADER true, NULL '');

UPDATE product
SET photo = 'pics/' || photo
WHERE photo IS NOT NULL AND photo <> '';
