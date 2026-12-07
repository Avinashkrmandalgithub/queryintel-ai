from uuid import UUID


class UserRepository:

    @staticmethod
    def create_user(conn, name, email, password_hash):

        return conn.execute(
            """
            INSERT INTO app.users (
                name,
                email,
                password_hash
            )
            VALUES (%s, %s, %s)

            RETURNING
                id,
                name,
                email,
                role,
                is_active,
                created_at
            """,
            (
                name,
                email.lower(),
                password_hash,
            ),
        ).fetchone()

    @staticmethod
    def get_by_email(conn, email):

        return conn.execute(
            """
            SELECT
                id,
                name,
                email,
                password_hash,
                role,
                is_active,
                created_at

            FROM app.users

            WHERE email = %s
            """,
            (email.lower(),),
        ).fetchone()

    @staticmethod
    def get_by_id(conn, user_id: UUID):

        return conn.execute(
            """
            SELECT
                id,
                name,
                email,
                role,
                is_active,
                created_at

            FROM app.users

            WHERE id = %s
            """,
            (user_id,),
        ).fetchone()
