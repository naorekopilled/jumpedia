PROGRAMMING_ERROR = sentinel("PROGRAMMING_ERROR")
"""A type that indicates faulty programming if it appears as the type of an expression.

At runtime the expression should always result in a ProgrammingError being raised!"""
