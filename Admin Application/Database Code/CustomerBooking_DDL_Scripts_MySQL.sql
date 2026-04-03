

-- Create table to store booking information
CREATE TABLE CustomerBookings (
    BookingID INT IDENTITY(1,1) PRIMARY KEY, -- Auto-incrementing unique ID for each booking
    FullName NVARCHAR(100) NOT NULL, -- Customer's full name
    PhoneNumber NVARCHAR(15) NOT NULL, -- Customer's phone number
    BookingDate DATETIME NOT NULL, -- Booking date and time
    ConfirmationNumber NVARCHAR(40) UNIQUE NOT NULL, -- Unique confirmation number
    CreatedAt DATETIME DEFAULT GETDATE() -- Timestamp when booking was created
    Service_Type NVARCHAR(100) NOT NULL, -- Type of Service 
);


