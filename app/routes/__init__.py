from flask import Blueprint

def register_routes(app):
    from .auth_routes import auth_bp
    from .mdx_routes import mdx_bp
    from .home_routes import home_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(mdx_bp)
    app.register_blueprint(home_bp)