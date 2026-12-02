CREATE TABLE IF NOT EXISTS bot_settings (
    id INT PRIMARY KEY DEFAULT 1,
    start_photo_url TEXT NOT NULL,
    welcome_text TEXT NOT NULL,
    how_to_buy_text TEXT NOT NULL,
    complaint_text TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bot_buttons (
    id INT AUTO_INCREMENT PRIMARY KEY,
    slot_order INT NOT NULL UNIQUE,
    section ENUM('top', 'bottom_left', 'bottom_right') NOT NULL,
    badge_emoji VARCHAR(16) NOT NULL DEFAULT '🟦',
    label VARCHAR(100) NOT NULL,
    action_type ENUM('callback', 'url') NOT NULL DEFAULT 'callback',
    action_value VARCHAR(255) NOT NULL DEFAULT 'info'
);

INSERT IGNORE INTO bot_settings (id, start_photo_url, welcome_text, how_to_buy_text, complaint_text)
VALUES (
    1,
    'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=1200',
    '<b>Welcome to Official Store & Support Bot!</b>\n\nNeeche diye gaye options mein se apna option chuniye:',
    '<b>How to Buy:</b>\n1. Apna item ya plan select karein.\n2. Admin ya payment instructions follow karein.\n3. Payment screenshot bhejein aur confirmation lein.',
    '<b>Complaint / Support:</b>\nApni complaint ya order ID yahan likh kar bhejein. Hamari team jald reply karegi.'
);

INSERT IGNORE INTO bot_buttons (slot_order, section, badge_emoji, label, action_type, action_value) VALUES
(1, 'top', '🟨', 'Button 1', 'callback', 'btn_1'),
(2, 'top', '🟦', 'Button 2', 'callback', 'btn_2'),
(3, 'top', '🟪', 'Button 3', 'callback', 'btn_3'),
(4, 'top', '🟨', 'Button 4', 'callback', 'btn_4'),
(5, 'top', '🟦', 'Button 5', 'callback', 'btn_5'),
(6, 'top', '🟪', 'Button 6', 'callback', 'btn_6'),
(7, 'top', '🟩', 'Button 7', 'callback', 'btn_7'),
(8, 'bottom_left', '🛒', 'How to Buy', 'callback', 'how_to_buy'),
(9, 'bottom_right', '📩', 'Complaint', 'callback', 'complaint');
