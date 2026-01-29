from sqlalchemy import text
from database import engine


DDL = """
CREATE TABLE IF NOT EXISTS mayson_request_logger (
    
    
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    ts_utc TIMESTAMP NOT NULL DEFAULT (UTC_TIMESTAMP()),
    

    method TEXT,
    path TEXT,
    status_code INTEGER,
    
    
    duration_ms DOUBLE,
    
    
    client_ip TEXT,
    user_agent TEXT,
    content_length INTEGER,
    query_params TEXT,
    style TEXT,
    message TEXT


) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

"""


def run() -> None:
    with engine.connect() as conn:
        conn.execute(text(DDL))
        conn.commit()


if __name__ == "__main__":
    run()


