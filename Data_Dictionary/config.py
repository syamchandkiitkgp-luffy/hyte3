# Configuration for Gemini API and models

# Multiple API keys for failover when rate limits are hit
API_KEYS = [
    'AIzaSyDBUd8sr431z1rVMx8Hh65IU4ytR2y4Y3U', 
    'AIzaSyAnhTfeywL_EWsF1e4gOEqQigK5ch-qpdg', 
    'AIzaSyAVSSFZBa_cYtd6Y1S4hpvYCLwKSIpQdL8', 
    'AIzaSyChQStUny-gPyDyevBRyHDqJf_XxSdestg', 
    'AIzaSyAzsLRl0YmZSrZcsby_tB36jInjfgr_QWI', 
    'AIzaSyAxRxfAfIXdp-7hU8vwAzDZ6dVbvlSi7G4', 
    'AIzaSyDJXILBiaJcAbaKbnFLPW428xzzWS00QXU', 
    'AIzaSyAWxz0R2TyJPA29m53JaebVf-TSVHOJJWQ', 
    'AIzaSyCxASN0KjuRXLzc8tayJKFS6A3z8CvYtNM', 
    'AIzaSyDkAUMHBD5Bs3eV8ZsX0W_tNYB-H-bCXvM', 
    'AIzaSyC-X96g0o_090uvHaDMH5J-1ndAFrwKkPA', 
    'AIzaSyASu-9PqYBwRg8-ck48-AlQALUqulTht-c', 
    'AIzaSyBF0qPmhu0dGrOz6t_FitcgWlRyIhus9Jo', 
    'AIzaSyAUmvdbPPjhOIHfsIfLQFpIPLhV6tl4a7o', 
    'AIzaSyAULfZrHRmPadn2b6wGNB5TTN0i1wVs0Lk', 
    'AIzaSyDPpTEjCqUVIV_1AXoXWYZgjb4rJny9HqI', 
    'AIzaSyCXYu4beRhVbYdR4dpjBKkZVHguvUvl4DY', 
    'AIzaSyDWLUHWWVQA9tZuwvrokKWSMw7Yj27wMMU', 
    'AIzaSyBZt26dZTBWZ2mZnwJJhBspyFvCg8nOBWQ', 
    'AIzaSyBLF05j_zWgnhVdxDI_s4p9jA1W7xSZtCc', 
    'AIzaSyAC2s2-AyFFPkTfjW-iBoG4x7R9sOkYvas', 
    'AIzaSyARzSOm5FPDB6CE_UwR5W3WOspFY6D3yI4', 
    'AIzaSyDGmkf-qftHfw8TPof2vNDGfJbW2DY_zo4', 
    'AIzaSyD0BFvFFjla5PKBSae6GELY01i6FXXnPfk', 
    'AIzaSyCt_93DzD4q-uJfeIeYklC7QWp07c8XMZg', 
    'AIzaSyABzbX0GNV5NUoTkFgX5l-AB24jU3wYc30', 
    'AIzaSyAsCJ7JrMwqfXNrYiFKlCAOw-xT2jNTvO0', 
    'AIzaSyBqxxgDhHmvjdAp-KtJk50_2OKauB47790', 
    'AIzaSyAxHPnyzldHldW87eRF-iZG5OcFTHjF9CU', 
    'AIzaSyBjV9wyJ2FsgDJ7JlNYJ-F8oM4QXN59s0Q', 
    'AIzaSyBvbBNpeqbp4WWLHUq2NDdTtKUZqgdqsKk',
    'AIzaSyC4ftqCMJwKmCX8yD-45TViFRGKQueIx6g',
    'AIzaSyATrvtQUrScQbg1WMsgXtqCCYFvcsqkLtg',
    'AIzaSyDREC60OY_mX3rCMLrJVjBZYueq7UswYss',
    'AIzaSyDwjM65sw-rHzJF7Q-gyvAoHsPCtAk3Wko',
    'AIzaSyCvCLw1h6Nw9CsCBUAhcIkJzYlo0v1xW1c',
    'AIzaSyDUqOYfmY0N-9ulLUW1pMzRMIiOfdxuB0c',
    'AIzaSyDM78Ej4JuEHRl9RP3segJbI1GcZAMial4',
    'AIzaSyB-V2F8a87R1KMLeYQPrK7TYEGeAKrDyCQ',
    'AIzaSyCsngfFHae5EuzK865RJ-PsOyqKKxW-Itc',
    'AIzaSyCLhA3QKJ5tvi9yEtTUT656252o4Vg_3y4'
     
]

# Backward compatibility
API_KEY = API_KEYS[0]

# List of models to try in order (for rate limit rotation)
MODELS = [
    'gemini-3-flash-preview',
    'gemini-3-pro-preview', 
    'gemini-2.5-pro',
    'gemini-2.5-flash',
    'gemini-2.5-flash-lite'
]


# Validation settings
MAX_VALIDATION_ATTEMPTS = 3
VALIDATION_TIMEOUT = 300  # seconds
SAMPLE_SIZE = 10000  # rows for validation
