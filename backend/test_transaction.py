from app.core.database import client


def test_transaction_support():
    try:
        with client.start_session() as session:

            session.start_transaction()

            # Transaction-এর ভিতরে একটি real database operation
            client.test_database.transaction_test.insert_one(
                {"test": True},
                session=session,
            )

            session.abort_transaction()

        print("SUCCESS: MongoDB transactions are supported.")

    except Exception as error:
        print("FAILED: MongoDB transaction test failed.")
        print("Error:", error)


if __name__ == "__main__":
    test_transaction_support()