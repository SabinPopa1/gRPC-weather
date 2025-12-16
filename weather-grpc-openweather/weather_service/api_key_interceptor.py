import grpc

class ApiKeyInterceptor(grpc.ServerInterceptor):
    def __init__(self, expected_api_key: str, header_name: str = "x-api-key"):
        self.expected_api_key = expected_api_key
        self.header_name = header_name

    def intercept_service(self, continuation, handler_call_details):
        meta = dict(handler_call_details.invocation_metadata or [])
        provided = meta.get(self.header_name)

        handler = continuation(handler_call_details)
        if handler is None:
            return None

        if provided != self.expected_api_key:
            if handler.unary_unary:
                def unauth(request, context):
                    context.abort(grpc.StatusCode.UNAUTHENTICATED, "Missing or invalid x-api-key")
                return grpc.unary_unary_rpc_method_handler(
                    unauth,
                    request_deserializer=handler.request_deserializer,
                    response_serializer=handler.response_serializer,
                )

        return handler
