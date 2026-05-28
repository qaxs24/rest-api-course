from flask import Flask
from flask_restful import Api
from flasgger import Swagger
from resources.book import BookListResource, BookResource

app = Flask(__name__)

swagger_template = {
    "info": {
        "title": "Library Flask API",
        "version": "1.0.0",
    },
    "definitions": {
        "BookStatus": {
            "type": "string",
            "enum": ["available", "issued"]
        },
        "BookCreate": {
            "type": "object",
            "required": ["title", "author", "status", "year"],
            "properties": {
                "title": {"type": "string", "example": "Кобзар"},
                "author": {"type": "string", "example": "Тарас Шевченко"},
                "description": {"type": "string", "example": "Збірка віршів"},
                "status": {"$ref": "#/definitions/BookStatus"},
                "year": {"type": "integer", "example": 1840}
            }
        },
        "BookResponse": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "title": {"type": "string"},
                "author": {"type": "string"},
                "description": {"type": "string"},
                "status": {"$ref": "#/definitions/BookStatus"},
                "year": {"type": "integer"}
            }
        }
    }
}

app.config['SWAGGER'] = {
    'title': 'Library Flask API',
    'uiversion': 3
}

swagger = Swagger(app, template=swagger_template)
api = Api(app)

api.add_resource(BookListResource, '/books/')
api.add_resource(BookResource, '/books/<string:book_id>')

if __name__ == '__main__':
    app.run(debug=True, port=8000)