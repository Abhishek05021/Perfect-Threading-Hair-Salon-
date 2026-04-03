


-- Create table to store booking information
CREATE TABLE CustomerBookings (
    BookingID INT AUTO_INCREMENT PRIMARY KEY,                      -- Primary Key
    FullName VARCHAR(100) NOT NULL,                                -- Customer's full name
    PhoneNumber VARCHAR(15) NOT NULL,                              -- Customer's phone number
    BookingDate DATE NOT NULL,                                     -- Preferred booking date only
    BookingTime TIME NOT NULL,                                     -- Preferred time (24-hr format)
    ConfirmationNumber VARCHAR(40) NOT NULL UNIQUE,                -- Unique confirmation number
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,                  -- Timestamp when booking was created
    Service_Type VARCHAR(100) NOT NULL,                            -- Type of service selected
    Status ENUM('Booked', 'waiting', 'walkin', 'moved', 'rejected') DEFAULT 'Booked', -- Booking status
    Location VARCHAR(100) NOT NULL                                 -- Salon location
);
