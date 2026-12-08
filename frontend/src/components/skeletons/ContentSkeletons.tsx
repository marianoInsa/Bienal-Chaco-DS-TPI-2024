import { Skeleton } from "@/components/ui/skeleton";
import { LoadingStatus } from "@/components/ui/loading-status";

export function SculptureCardSkeleton() {
  return (
    <div
      aria-hidden="true"
      aria-busy="true"
      className="bg-white border rounded-lg w-full max-w-[450px] h-[620px]"
    >
      <div className="flex items-center justify-between p-3">
        <Skeleton className="h-4 w-32 ml-2" />
        <Skeleton className="h-8 w-8 rounded-full mr-2" />
      </div>
      <Skeleton className="h-[420px] w-full rounded-none" />
      <div className="p-3 space-y-2">
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-2/3" />
      </div>
    </div>
  );
}

export function AuthorCardSkeleton() {
  return (
    <div
      aria-hidden="true"
      aria-busy="true"
      className="bg-white border rounded-lg w-full max-w-sm overflow-hidden"
    >
      <Skeleton className="h-[400px] w-full rounded-none" />
      <div className="p-4 sm:p-6">
        <div className="mb-4 space-y-2">
          <Skeleton className="h-6 w-3/4" />
          <Skeleton className="h-4 w-1/3" />
        </div>
        <div className="space-y-2">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-11/12" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-4/5" />
        </div>
        <div className="mt-4">
          <Skeleton className="h-4 w-1/2" />
        </div>
      </div>
    </div>
  );
}

export function CarouselSkeleton() {
  return (
    <div
      aria-hidden="true"
      aria-busy="true"
      className="relative w-full h-[500px] overflow-hidden"
    >
      <div className="relative z-10 w-full h-full max-w-screen-xl mx-auto overflow-hidden">
        <div className="flex items-center justify-center h-full py-14">
          {Array.from({ length: 3 }).map((_, index) => (
            <div
              key={index}
              className="flex justify-center shrink-0 basis-full lg:basis-1/3"
            >
              <Skeleton className="h-[50vh] w-[53vh] shrink-0 rounded-xl" />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export function ModelSkeleton() {
  return (
    <Skeleton
      aria-busy="true"
      className="w-full max-w-[500px] aspect-square rounded-xl"
    />
  );
}

export function PageSkeleton() {
  return (
    <div className="container mx-auto px-4 py-8">
      <LoadingStatus message="Cargando contenido..." />
      <div
        aria-hidden="true"
        aria-busy="true"
        className="mx-auto max-w-5xl space-y-8"
      >
        <div className="space-y-3">
          <Skeleton className="h-8 w-2/3 max-w-sm" />
          <Skeleton className="h-4 w-1/2 max-w-xs" />
        </div>
        <Skeleton className="h-64 w-full rounded-lg" />
        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          {Array.from({ length: 3 }).map((_, index) => (
            <Skeleton key={index} className="h-40 w-full rounded-lg" />
          ))}
        </div>
      </div>
    </div>
  );
}
