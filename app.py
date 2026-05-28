from flask import Flask
from flask_restful import Api
from flasgger import Swagger
from resources.book import BookListResource, BookResource

app = Flask(__name__)

app.config['SWAGGER'] = {
    'title': 'Library Flask API',
    'uiversion': 3
}
swagger = Swagger(app)

api = Api(app)

api.add_resource(BookListResource, '/books/')
api.add_resource(BookResource, '/books/<string:book_id>')

if __name__ == '__main__':
    app.run(debug=True, port=8000)