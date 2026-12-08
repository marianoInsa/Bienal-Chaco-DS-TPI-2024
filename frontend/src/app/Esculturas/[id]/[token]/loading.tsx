import { Skeleton } from "@/components/ui/skeleton";
import { LoadingStatus } from "@/components/ui/loading-status";

export default function Loading() {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <LoadingStatus message="Cargando escultura..." />
      <div
        aria-hidden="true"
        aria-busy="true"
        className="bg-white rounded-lg w-full max-w-[1000px] h-[90vh] md:h-[600px] overflow-hidden relative"
      >
        <div className="flex flex-col md:flex-row h-full">
          <Skeleton className="w-full md:w-1/2 h-[40vh] md:h-full rounded-none" />
          <div className="w-full md:w-1/2 p-4 md:p-6">
            <Skeleton className="h-7 w-3/4" />
            <div className="mt-6 space-y-2">
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-5/6" />
            </div>
            <div className="mt-6 space-y-2">
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-4 w-1/2" />
            </div>
            <div className="mt-8">
              <Skeleton className="h-10 w-56 max-w-full" />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
