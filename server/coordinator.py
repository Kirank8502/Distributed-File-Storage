from concurrent import futures
import grpc
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "generated"))

import file_pb2
import file_pb2_grpc
from storage_node import StorageNode


class StorageService(file_pb2_grpc.StorageServicer):
    def __init__(self):
        # Creates 3 storage nodes to simulate replication
        self.nodes = [
            StorageNode("node-1"),
            StorageNode("node-2"),
            StorageNode("node-3"),
        ]

    def Upload(self, request, context):
        filename = request.filename
        data = request.data

        for node in self.nodes:
            node.store(filename, data)

        return file_pb2.FileResponse(
            message=f"File '{filename}' stored on {len(self.nodes)} nodes.",
            data=b"",
        )

    def Download(self, request, context):
        filename = request.filename

        # Try nodes in order, return from first one that has the file
        for node in self.nodes:
            data = node.retrieve(filename)
            if data is not None:
                print(f"[{node.name}] Served file: {filename}")
                return file_pb2.FileResponse(
                    message=f"File '{filename}' downloaded from {node.name}.",
                    data=data,
                )

        context.set_code(grpc.StatusCode.NOT_FOUND)
        context.set_details(f"File '{filename}' not found on any node.")
        return file_pb2.FileResponse(message="", data=b"")


def serve(port: int = 50051):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    file_pb2_grpc.add_StorageServicer_to_server(StorageService(), server)
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    print(f"Coordinator gRPC server listening on port {port}...")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
