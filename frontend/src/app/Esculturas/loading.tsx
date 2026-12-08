import { Skeleton } from "@/components/ui/skeleton";
import { LoadingStatus } from "@/components/ui/loading-status";
import { SculptureCardSkeleton } from "@/components/skeletons/ContentSkeletons";

export default function Loading() {
  return (
    <div className="container mx-auto px-4">
      <LoadingStatus message="Cargando esculturas..." />
      <div className="max-w-xl mx-auto mt-8">
        <Skeleton className="h-10 w-full max-w-md mx-auto" />
      </div>
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array.from({ length: 6 }).map((_, index) => (
            <div
              key={index}
              className="w-full max-w-[450px] justify-self-center"
            >
              <SculptureCardSkeleton />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
