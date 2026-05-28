from flask_restful import Resource, reqparse, abort
from models.database import books_db
import uuid

post_parser = reqparse.RequestParser()
post_parser.add_argument('title', type=str, required=True, help="Назва обов'язкова")
post_parser.add_argument('author', type=str, required=True, help="Автор обов'язковий")
post_parser.add_argument('description', type=str)
post_parser.add_argument('status', type=str, required=True, choices=('available', 'issued'))
post_parser.add_argument('year', type=int, required=True)

get_parser = reqparse.RequestParser()
get_parser.add_argument('status', type=str, location='args')
get_parser.add_argument('author', type=str, location='args')
get_parser.add_argument('sort_by', type=str, location='args', choices=('title', 'year'))

class BookListResource(Resource):
    def get(self):
        """
        Отримання всіх книг з фільтрацією та сортуванням
        ---
        tags:
          - Books
        parameters:
          - in: query
            name: status
            type: string
            enum: [available, issued]
          - in: query
            name: author
            type: string
          - in: query
            name: sort_by
            type: string
            enum: [title, year]
        responses:
          200:
            description: Список книг
        """
        args = get_parser.parse_args()
        result = books_db.copy()

        if args.get('status'):
            result = [b for b in result if b['status'] == args['status']]
        if args.get('author'):
            result = [b for b in result if b['author'].lower() == args['author'].lower()]

        if args.get('sort_by') == 'title':
            result.sort(key=lambda x: x['title'])
        elif args.get('sort_by') == 'year':
            result.sort(key=lambda x: x['year'])

        return result, 200

    def post(self):
        """
        Додавання нової книги
        ---
        tags:
          - Books
        parameters:
          - in: body
            name: body
            schema:
              type: object
              required:
                - title
                - author
                - status
                - year
              properties:
                title:
                  type: string
                author:
                  type: string
                description:
                  type: string
                status:
                  type: string
                  enum: [available, issued]
                year:
                  type: integer
        responses:
          201:
            description: Книгу створено
        """
        args = post_parser.parse_args()
        book = {
            "id": str(uuid.uuid4()),
            "title": args['title'],
            "author": args['author'],
            "description": args.get('description'),
            "status": args['status'],
            "year": args['year']
        }
        books_db.append(book)
        return book, 201


class BookResource(Resource):
    def get(self, book_id):
        """
        Отримання книги за ID
        ---
        tags:
          - Books
        parameters:
          - in: path
            name: book_id
            type: string
            required: true
        responses:
          200:
            description: Знайдена книга
          404:
            description: Книгу не знайдено
        """
        book = next((b for b in books_db if b['id'] == book_id), None)
        if not book:
            abort(404, message="Книгу не знайдено")
        return book, 200

    def delete(self, book_id):
        """
        Видалення книги
        ---
        tags:
          - Books
        parameters:
          - in: path
            name: book_id
            type: string
            required: true
        responses:
          204:
            description: Книгу видалено
        """
        global books_db
        books_db[:] = [b for b in books_db if b['id'] != book_id]
        return '', 204