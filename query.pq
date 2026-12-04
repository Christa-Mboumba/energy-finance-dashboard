let
    Source = Odbc.Query("dsn=EnergyPortfolio01", "SELECT * FROM reporting")
in
    Source
