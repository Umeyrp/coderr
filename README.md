# Coderr Backend

Coderr Backend is a Django REST API for a marketplace where business users publish offers and customers can place orders and leave reviews. It also provides authentication and user profiles. The project is intended to serve a separate frontend application.

## Quickstart

### Requirements

- Python 3.12 or newer (required by the pinned Django version)
- pip

### Install and run

1. Clone the repository and open its project directory.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Create your local environment file from the example:

   ```powershell
   Copy-Item .env.example .env
   ```

   Set a unique `DJANGO_SECRET_KEY` in `.env`. The `.env` file is ignored by Git. Set `DJANGO_DEBUG=False` outside local development.

5. Create the local database tables:

   ```bash
   python manage.py migrate
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

7. Create an administrator account when needed:

   ```bash
   python manage.py createsuperuser
   ```

The API and Django admin are then available from the local development server. Most API views require token authentication.

## Usage

The API is organized around registration and login, profiles, offers, orders, and reviews. Use the registration and login views to create an account and obtain an authentication token. Send that token with authenticated API requests using the `Authorization: Token <token>` header. Business accounts can manage offers; permissions on the API determine which users can access or modify each resource.

Offers contain nested package details. Offer creation sends the offer data, including its details, as JSON. An image can be uploaded after creation with a multipart update request for the created offer. Profile images are uploaded as files through profile updates.

The local development configuration is in `core/settings.py`. It uses SQLite and stores uploaded files in the local media directory. Adjust the database, allowed hosts, CORS origins, media storage, and Django security settings there for your environment. Before deploying, provide a unique secret key through a secure configuration mechanism, disable debug mode, and set appropriate allowed hosts; never commit secrets.

## Project structure

- `core/` — Django project settings and root URL configuration
- `auth_app/` — custom user model, registration, and login
- `profile_app/` — user profiles
- `offer_app/` — offers and offer package details
- `order_app/` — orders
- `review_app/` — reviews
- Each app's `api/` directory contains its API views, serializers, and related routing or permissions.

## Tests

The Django test suites cover API behavior for authentication, profiles, offers, orders, and reviews. Run the tests with:

```bash
python manage.py test
```

## Notes

- The default settings are for local development and are not production-ready.
- Uploaded media is stored locally by default; production deployments should configure persistent media storage.
- The repository does not currently include a license file.

## Contributing

Contributions are welcome. Please keep changes focused and include or update Django tests for behavior changes.

## License

No `LICENSE` file is currently included, so the project has no declared license. Add a license file before redistributing the project.
