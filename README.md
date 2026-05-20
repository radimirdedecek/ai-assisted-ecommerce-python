# eCommerce Store - Full-stack Python eShop developed via Agentic Programming

A modern, fully-featured eCommerce web application built with Flask, SQLAlchemy, and Bootstrap.
Demonstrates autonomous code generation, project scaffolding, and database seeding using VS Code + Cline + DeepSeek-V3.1

## Features

- **User Authentication**: Registration, login, logout, and profile management
- **Product Catalog**: Browse products by category with search and filtering
- **Shopping Cart**: Add, update, and remove items from cart with real-time updates
- **Stripe Payment Integration**: Secure checkout with Stripe payment processing
- **Responsive Design**: Mobile-friendly Bootstrap interface
- **Admin Dashboard**: Product and order management for administrators
- **RESTful API**: JSON endpoints for cart and product data
- **Placeholder Images**: Auto-generated product images for development

## Recent Improvements

### Stripe Payment Integration
- **Secure Checkout**: Integrated Stripe for handling payment processing
- **Test Mode Ready**: Configured with test API keys for development
- **Payment Forms**: Custom checkout forms with Stripe Elements
- **Order Confirmation**: Automatic order creation upon successful payment

### Shopping Cart & Basket Enhancements
- **Real-time Updates**: Cart updates without page reloads using JavaScript
- **Quantity Management**: Adjust item quantities directly in cart view
- **Cart Persistence**: Cart items persist across user sessions
- **Price Calculations**: Automatic subtotal, tax, and total calculations
- **Empty State Handling**: User-friendly empty cart messages

### Product Images & Placeholders
- **Auto-generated Images**: Created placeholder JPEGs for all sample products
- **Valid File Structure**: Properly formatted minimal JPEG files
- **404 Prevention**: Eliminated missing image errors in development
- **Image Management**: Organized static assets in `/static/images/` directory

## Tech Stack

- **Backend**: Python 3.13, Flask 2.3.3
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Bootstrap 5.3, JavaScript, Jinja2 templates
- **Authentication**: Flask-Login, Flask-Bcrypt
- **Forms**: Flask-WTF with WTForms validation

## Project Structure

```
ecommerce_web/
├── app/
│   ├── __init__.py          # Flask application factory
│   ├── models.py            # SQLAlchemy database models
│   ├── forms.py             # WTForms for user input validation
│   ├── routes/              # Blueprint routes
│   │   ├── main.py          # Main pages (home, about, contact)
│   │   ├── auth.py          # Authentication routes
│   │   ├── products.py      # Product listing and management
│   │   ├── cart.py          # Shopping cart functionality
│   │   └── orders.py        # Order management
│   ├── templates/           # Jinja2 templates
│   │   ├── base.html        # Base template with navigation
│   │   ├── home.html        # Home page
│   │   ├── products/        # Product-related templates
│   │   ├── auth/            # Authentication templates
│   │   └── ...
│   └── static/              # Static assets
│       ├── css/
│       ├── js/
│       └── images/
├── requirements.txt         # Python dependencies
├── run.py                   # Application entry point
└── README.md               # This file
```

## Database Models

- **User**: User accounts with authentication
- **Product**: Products with name, description, price, stock
- **Category**: Product categories
- **CartItem**: Shopping cart items
- **Order**: Customer orders
- **OrderItem**: Individual items in orders

## Installation

### Prerequisites
- Python 3.13 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ecommerce_web
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   export FLASK_APP=run.py
   export FLASK_ENV=development
   export SECRET_KEY=your-secret-key-here
   ```

5. **Run the application**
   ```bash
   python run.py
   ```

6. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Usage

### As a Customer
1. **Browse Products**: Visit the products page to see all available items with placeholder images
2. **Filter and Search**: Use category filters and search functionality
3. **View Product Details**: Click on any product to see detailed information
4. **Add to Cart**: Log in and add products to your shopping cart
5. **Checkout**: Complete purchases with secure Stripe payment processing

### As an Administrator
1. **Admin Access**: Log in with an admin account
2. **Manage Products**: Add, edit, or delete products from the admin dashboard
3. **View Orders**: Monitor customer orders and order status

## API Endpoints

- `GET /api/products` - Get product list (with optional category and search filters)
- `GET /api/cart` - Get current user's cart items (requires authentication)
- `GET /api/cart/count` - Get cart item count (requires authentication)

## Development

### Running in Development Mode
```bash
export FLASK_ENV=development
python run.py
```

The application will automatically reload on code changes.

### Database Migrations
For production, consider using Flask-Migrate for database migrations:
```bash
pip install flask-migrate
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### Testing
To run tests (when implemented):
```bash
python -m pytest
```

## Deployment

### Production Considerations
1. **Use a production WSGI server** (Gunicorn, uWSGI)
2. **Set up a proper database** (PostgreSQL, MySQL)
3. **Configure environment variables** for production
4. **Set up SSL/TLS** for secure connections
5. **Use a CDN** for static assets
6. **Implement proper logging and monitoring**

### Example Gunicorn Deployment
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Flask documentation and community
- Bootstrap for the responsive design framework
- Font Awesome for icons
- All contributors and testers

## Support

For support, please open an issue in the GitHub repository or contact the development team.

---

**Note**: This is a development project. For production use, additional security measures, testing, and optimization are required.
